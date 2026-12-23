// Quay clip có đủ vân và ánh sáng từ trình xem, từng khung một nên không rớt hình, kèm nhoè chuyển động.
// node quay.cjs ra.mp4 [kho=1920x1080] [mau=8] [cua=0.5] [thu=5] "act=07 Chém mat=84,9,78 dich=-2,25,15 mo=22 [tu=1 den=181] [cham=2] [vong=1] [nguoi=1]" ...
//   mỗi chuỗi là một cảnh, ghép nối tiếp. Toạ độ hệ trình xem: X trái phải, Y lên, Z về phía trước nhân vật (Blender x,y,z -> x,z,-y); mo là góc mở dọc (độ)
//   cham=2 quay chậm gấp đôi, mau là số lượt vẽ gộp cho một khung, cua là phần khung mà cửa trập mở, thu=N chỉ chụp N khung rải đều ra ảnh để xem trước
const path = require('path'), fs = require('fs'), { spawn } = require('child_process'), { pathToFileURL } = require('node:url')
const { chromium } = require(require('./lemo.cjs') + 'playwright-core')
const CFG = JSON.parse(fs.readFileSync(path.resolve(__dirname, '../thong-so.json'), 'utf8'))
const doc = s => { const o = {}; for (const m of s.matchAll(/(\w+)=((?:(?!\s\w+=).)+)/g)) o[m[1]] = m[2].trim(); return o }
const [ra, ...ds] = process.argv.slice(2), chung = {}, canh = []
for (const a of ds) /^act=/.test(a) ? canh.push(doc(a)) : Object.assign(chung, doc(a))
const [W, H] = (chung.kho || '1920x1080').split('x').map(Number), MAU = +(chung.mau || 8), CUA = +(chung.cua || 0.5), THU = +(chung.thu || 0), FPS = 30

;(async () => {
  const b = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=d3d11', '--ignore-gpu-blocklist', '--enable-gpu'] })
  try {
    const p = await b.newPage({ viewport: { width: 900, height: 600 }, deviceScaleFactor: 1 })
    p.setDefaultTimeout(90000)
    await p.goto(pathToFileURL(path.resolve(__dirname, '..', chung.trang || CFG.tep + '.html')).href, { waitUntil: 'domcontentloaded' })
    await p.waitForFunction(() => !document.querySelector('#status').textContent.includes('Đang mở'))
    const ten = await p.evaluate(([w, h]) => {
      NX.renderer.setPixelRatio(1); NX.renderer.setSize(w, h, false); NX.cam.aspect = w / h
      const c = document.createElement('canvas'); c.width = w; c.height = h
      const g = c.getContext('2d', { willReadFrequently: true })
      // nền giống trang: loang tròn từ xám sáng ra xám tối
      const n = document.createElement('canvas'); n.width = w; n.height = h
      const q = n.getContext('2d'), r = q.createRadialGradient(0, 0, 0, 0, 0, 1)
      r.addColorStop(0, '#767988'); r.addColorStop(.55, '#50525f'); r.addColorStop(1, '#363842')
      q.setTransform(w * 1.2 / 1, 0, 0, h * .9, w * .5, h * .38); q.fillStyle = r; q.fillRect(-1, -1, 3, 3)
      window.quay = { c, g, n, tong: null }
      return NX.ACT.map(a => a.getClip().name)
    }, [W, H])
    const kh = []
    canh.forEach((s, k) => {
      const i = ten.findIndex(n => n === s.act || n.startsWith(s.act + ' '))
      if (i < 0) throw Error('không có hành động ' + s.act)
      const so = x => x.split(',').map(Number), tu = +(s.tu || 1), den = +(s.den || 0), cham = +(s.cham || 1)
      kh.push({ k, i, mat: so(s.mat), dich: so(s.dich), mo: +(s.mo || 25), tu, den, cham, vong: +(s.vong || 1), nguoi: s.nguoi !== '0' })
    })
    const dai = await p.evaluate(() => NX.ACT.map(a => a.getClip().duration))
    const ds = []
    for (const s of kh) {
      const den = s.den || Math.round(dai[s.i] * FPS), n = Math.round((den - s.tu) * s.cham * s.vong)
      for (let f = 0; f < n; f++) ds.push({ s, t: (s.tu - 1 + (f / s.cham) % (den - s.tu)) / FPS, dt: CUA / FPS / s.cham })
    }
    const chon = THU ? Array.from({ length: THU }, (_, i) => ds[Math.floor((i + .5) * ds.length / THU)]) : ds
    const ff = THU ? null : spawn('ffmpeg', ['-y', '-v', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-', '-vf', 'scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', ra], { stdio: ['pipe', 'inherit', 'inherit'] })
    const t0 = Date.now()
    for (let f = 0; f < chon.length; f++) {
      const { s, t, dt } = chon[f]
      const u = await p.evaluate(([s, t, dt, mau, w, h]) => {
        const { c, g, n } = window.quay, { cam } = NX
        cam.position.set(...s.mat); cam.fov = s.mo; cam.updateProjectionMatrix(); cam.lookAt(...s.dich); cam.updateMatrixWorld()
        NX.scene.traverse(o => { if (o.isSprite || (o.isLineSegments && !o.material.vertexColors)) o.visible = false })
        const D = NX.ACT[s.i].getClip().duration
        let tong = window.quay.tong || (window.quay.tong = new Float32Array(w * h * 3))
        tong.fill(0)
        for (let k = 0; k < mau; k++) {
          NX.ve(s.i, Math.max(0, Math.min(D * .99999, t + dt * ((k + .5) / mau - .5))))
          g.globalAlpha = 1; g.drawImage(n, 0, 0); g.drawImage(NX.renderer.domElement, 0, 0, w, h)
          const d = g.getImageData(0, 0, w, h).data
          for (let i = 0, j = 0; i < tong.length; i += 3, j += 4) { const a = d[j] / 255, b = d[j + 1] / 255, e = d[j + 2] / 255; tong[i] += a * a; tong[i + 1] += b * b; tong[i + 2] += e * e }
        }
        const im = g.createImageData(w, h), d = im.data
        for (let i = 0, j = 0; i < tong.length; i += 3, j += 4) { d[j] = 255 * Math.sqrt(tong[i] / mau) + .5; d[j + 1] = 255 * Math.sqrt(tong[i + 1] / mau) + .5; d[j + 2] = 255 * Math.sqrt(tong[i + 2] / mau) + .5; d[j + 3] = 255 }
        g.putImageData(im, 0, 0)
        return c.toDataURL('image/jpeg', .95)
      }, [s, t, dt, MAU, W, H])
      const buf = Buffer.from(u.split(',')[1], 'base64')
      if (THU) fs.writeFileSync(ra.replace(/\.\w+$/, '') + `-${f}.jpg`, buf)
      else if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r))
      if (f === 4 || f % 100 === 99) console.log(`${f + 1}/${chon.length} khung, ${((Date.now() - t0) / (f + 1)).toFixed(0)} ms mỗi khung`)
    }
    if (ff) { ff.stdin.end(); const m = await new Promise(r => ff.on('close', r)); if (m) throw Error('ffmpeg lỗi ' + m); console.log(ra, (fs.statSync(ra).size / 1e6).toFixed(1), 'MB', (ds.length / FPS).toFixed(1), 'giây') }
  } finally { await b.close() }
})().catch(e => { console.error(String(e.message).slice(0, 1200)); process.exitCode = 1 })
