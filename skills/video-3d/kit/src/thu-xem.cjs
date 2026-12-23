// Mở trình xem trong Chrome thật, bấm mọi nút, so bộ máy khớp JS với rig Blender, chụp các góc.
// Dùng: node thu-xem.cjs [anh|khop|nut|vai|het]
const path = require('path')
const fs = require('fs')
const assert = require('node:assert/strict')
const { pathToFileURL } = require('node:url')
const { chromium } = require(require('./lemo.cjs') + 'playwright-core')
const viec = process.argv[2] || 'het'
const lam = k => viec === 'het' || viec === k
const TS = JSON.parse(fs.readFileSync(path.resolve(__dirname, '../thong-so.json'), 'utf8'))
const CFG = { ...JSON.parse(fs.readFileSync(__dirname + '/xem.json', 'utf8')), tep: TS.tep, cao: TS.cao_m }
const out = path.resolve(__dirname, '../review')
fs.mkdirSync(out, { recursive: true })
const KC = CFG.cao / 49

// chạy trong trang: đặt góc khớp chính theo mẫu rồi đo từng xương so với ma trận lấy trên rig Blender (Z lên -> Y lên)
function soKhop(m) {
  const { Vector3, Quaternion } = NX.T
  const r = []
  for (const s of m.mau) {
    NX.soMau(s)
    const tong = m.xuong.map((n, i) => {
      const e = s.M[i], v = NX.X[n].getWorldPosition(new Vector3()).sub(NX.model.position)
      const y = new Vector3(0, 1, 0).applyQuaternion(NX.X[n].getWorldQuaternion(new Quaternion()))
      const d = Math.hypot(v.x - e[0][3], -v.z - e[1][3], v.y - e[2][3])
      const g = Math.acos(Math.min(1, y.x * e[0][1] - y.z * e[1][1] + y.y * e[2][1])) * 57.3
      return [n, d, g]
    }).sort((a, b) => b[1] - a[1])
    r.push({ act: s.act, f: s.f, xa: tong[0], goc: tong.reduce((a, b) => b[2] > a[2] ? b : a), dau: tong.slice(0, 5).map(q => q[0] + ' ' + (q[1] * 1000).toFixed(0) + 'mm') })
  }
  return r
}

async function chinh() {
  const b = await chromium.launch({ channel: 'chrome', headless: true, args: ['--use-angle=d3d11', '--ignore-gpu-blocklist', '--enable-gpu'] })
  try {
    const p = await b.newPage({ viewport: { width: 1360, height: 900 }, deviceScaleFactor: 1 })
    const err = [], net = []
    p.setDefaultTimeout(90000)
    p.on('pageerror', e => err.push(e.message))
    p.on('console', e => { if (e.type() === 'error') err.push(e.text().slice(0, 900)) })
    p.on('request', r => { if (/^https?:/.test(r.url())) net.push(r.url()) })
    const t = Date.now()
    await p.goto(pathToFileURL(path.resolve(__dirname, '..', CFG.tep + '.html')).href, { waitUntil: 'domcontentloaded' })
    await p.waitForFunction(() => !document.querySelector('#status').textContent.includes('Đang mở'))
    const st = await p.innerText('#status')
    if (st.startsWith('Không')) throw Error(st + ' ' + err.join(' | '))
    const gpu = await p.evaluate(() => { const g = NX.renderer.getContext(), x = g.getExtension('WEBGL_debug_renderer_info'); return x ? g.getParameter(x.UNMASKED_RENDERER_WEBGL) : '' })
    console.log(st, `| mở ${((Date.now() - t) / 1000).toFixed(1)}s |`, gpu)
    const chup = async n => { await p.waitForTimeout(350); await p.screenshot({ path: `${out}/xem-${n}.png` }) }

    if (lam('khop')) {
      const m = JSON.parse(fs.readFileSync(path.resolve(__dirname, '../work/mau-khop.json'), 'utf8'))
      const kq = await p.evaluate(soKhop, m)
      const x = kq.reduce((a, c) => c.xa[1] > a.xa[1] ? c : a), g = kq.reduce((a, c) => c.goc[2] > a.goc[2] ? c : a)
      console.log(`Bộ máy khớp JS so với rig Blender: ${kq.length} tư thế, lệch xa nhất ${(x.xa[1] * 1000).toFixed(1)} mm (${x.xa[0]}, ${x.act} khung ${x.f}), lệch hướng nhất ${g.goc[2].toFixed(2)} độ (${g.goc[0]}, ${g.act} khung ${g.f})`)
      if (x.xa[1] > 0.02 * KC) console.log(kq.filter(k => k.xa[1] > 0.02 * KC).map(k => `${k.act} ${k.f}: ${k.dau.join(', ')}`).join('\n'))
      assert.ok(x.xa[1] < 0.05 * Math.max(KC, 0.2), 'bộ máy khớp lệch')
      await p.evaluate(() => { NX.soMau(null); NX.sangTay(false) })
    }

    const co = await p.evaluate(() => ({ vai: !!NX.VS, canh: NX.canh.length, khop: [...document.querySelectorAll('.khop')].map(e => e.dataset.n), ben: !!document.querySelector('#bL') }))
    if (lam('vai') && !co.vai) console.log('Mẫu không có vải, bỏ bài vải')
    if (lam('vai') && co.vai) {
      // giữa hành động cuối chuyển sang tự đặt dáng: vải không được giật; kéo đùi cao thì vải phải nằm ngoài giáp; thả yên thì vải dừng
      await p.selectOption('#angle', { index: 0 })
      await p.selectOption('#act', { index: await p.evaluate(() => NX.ACT.length - 1) })
      const doi = await p.evaluate(async () => {
        const nghi = ms => new Promise(r => setTimeout(r, ms)), V3 = NX.T.Vector3
        const vt = () => { NX.model.updateWorldMatrix(true, true); return NX.VS._chuoi().map(c => NX.X[c.ten].getWorldPosition(new V3())) }
        const t = document.querySelector('#tua'); t.value = .4; t.dispatchEvent(new Event('input'))
        await nghi(400)
        const a = vt(); NX.sangTay(true); const b = vt()
        return Math.max(...a.map((q, i) => q.distanceTo(b[i])))
      })
      await chup('vai0')
      await p.click('#mokhop')
      const keoDui = await p.evaluate(async () => {
        const nghi = ms => new Promise(r => setTimeout(r, ms)), f = () => new Promise(r => requestAnimationFrame(r))
        document.querySelector('#ve0').click()
        const o = document.querySelector('.khop[data-n=Thigh]').querySelectorAll('input')[0]
        const g = document.querySelector('.khop[data-n=Shin]').querySelectorAll('input')[0]
        document.querySelector('#bR').click(); if (document.querySelector('#doixung').getAttribute('aria-pressed') === 'true') document.querySelector('#doixung').click()
        let lun = -9
        for (let i = 0; i <= 40; i++) { o.value = 70 * i / 40; o.dispatchEvent(new Event('input')); g.value = 85 * i / 40; g.dispatchEvent(new Event('input')); await f(); lun = Math.max(lun, NX.VS.lun()[0]) }
        const t0 = performance.now()
        while (NX.yen() < 20 && performance.now() - t0 < 25000) await nghi(100)
        const s = (performance.now() - t0) / 1000
        const M = new Float64Array(12 * NX.CO.vai.xuong.length), t1 = performance.now()
        NX.CO.vai.xuong.forEach((n, i) => { const e = NX.X[n].matrixWorld.elements; for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) M[12 * i + 4 * r + c] = e[4 * c + r] })
        for (let i = 0; i < 60; i++) NX.VS.khung(M, 1 / 60, null)
        return { lun, yen: NX.yen(), s, ms: (performance.now() - t1) / 60, cuoi: NX.VS.lun() }
      })
      await chup('vai1')
      await p.click('#thoi')
      await p.waitForTimeout(3500)
      const gio = await p.evaluate(() => [NX.VS.nhanh(), NX.VS.lun()[0]])
      await chup('vai2')
      await p.click('#thoi')
      await p.click('#play')
      await p.click('#mokhop')
      console.log(`Vải sống: chuyển dáng lệch ${doi.toFixed(2)} m; kéo đùi 70 độ mặt vải cách giáp ít nhất ${(-keoDui.lun).toFixed(2)} m, yên sau ${keoDui.s.toFixed(1)} s, ${keoDui.ms.toFixed(1)} ms mỗi khung; có gió nhanh nhất ${gio[0].toFixed(1)} m/s, cách giáp ${(-gio[1]).toFixed(2)} m`)
      assert.ok(doi < 1.2 * KC, 'vải giật khi chuyển sang tự đặt dáng ' + doi)
      assert.ok(keoDui.lun < 0 && keoDui.cuoi[0] < 0 && gio[1] < 0, 'vải lún vào giáp ' + JSON.stringify([keoDui, gio]))
      assert.ok(keoDui.yen >= 20 && gio[0] > 0.5 * Math.sqrt(KC), 'vải không yên hoặc gió không thổi ' + JSON.stringify([keoDui, gio]))
    }

    if (lam('anh')) {
      await p.click('#play')
      for (let i = 0; i < CFG.goc_nhin.length; i++) {
        await p.selectOption('#angle', { index: i })
        await p.waitForTimeout(1300)
        await chup('g' + i)
      }
    }

    if (lam('nut')) {
      await p.selectOption('#angle', { index: 0 })
      if (await p.getAttribute('#play', 'aria-pressed') !== 'true') await p.click('#play')
      const n = await p.evaluate(() => NX.ACT.length)
      for (let i = 0; i < n; i++) {
        await p.selectOption('#act', { index: i })
        await p.waitForTimeout(1500)
        await chup('a' + i)
      }
      const nhip = await p.evaluate(() => new Promise(r => { let k = 0; const t0 = performance.now(); const f = () => { k++; performance.now() - t0 < 2500 ? requestAnimationFrame(f) : r(k / 2.5) }; f() }))
      await p.click('#xuong')
      await p.selectOption('#giap', 'mo')
      await p.waitForTimeout(500)
      await chup('xuong')
      await p.selectOption('#giap', 'thao')
      await chup('thao')
      await p.selectOption('#giap', 'du')
      assert.ok(await p.evaluate(() => NX.giapDu()), 'chọn lại Giáp đủ mà giáp chưa hiện lại')
      await p.click('#xuong')
      for (const k of ['wire', 'wire', 'nguoi', 'nguoi', 'orbit', 'orbit']) await p.click('#' + k)
      for (const e of await p.$$('#lop button')) await e.click()
      await chup('chithan')
      for (const e of await p.$$('#lop button')) await e.click()
      await p.click('#mokhop')
      const keo = (nhan, k, v) => p.evaluate(([a, j, x]) => {
        const d = document.querySelector(`.khop[data-n="${a}"]`)
        if (!d) return
        const i = d.querySelectorAll('input')[j]
        i.value = x
        i.dispatchEvent(new Event('input'))
      }, [nhan, k, v])
      await p.click('#ve0')
      assert.ok(await p.evaluate(() => NX.tay()))
      await keo('Thigh', 0, 62)
      await keo('Shin', 0, 84)
      await keo('UpperArm', 2, -55)
      await keo('Forearm', 0, 80)
      await keo('nam', 0, 70)
      await chup('khop')
      await p.click('#ve0')
      await p.click('#bL')
      await keo('UpperArm', 2, -60)
      const lr = await p.evaluate(() => [NX.K.goc('UpperArm.L')[2], NX.K.goc('UpperArm.R')[2]])
      assert.ok(Math.abs(lr[0] - 60) < 0.1 && Math.abs(lr[1]) < 0.1, 'chỉnh một bên ' + lr)
      await p.click('#doixung')
      await p.click('#layday')
      await chup('lay')
      await p.click('#play')
      assert.ok(!(await p.evaluate(() => NX.tay())))
      await p.click('#mokhop')
      if (co.canh) {
        await p.evaluate(() => { const i = document.querySelector('#mo'); i.value = 1; i.dispatchEvent(new Event('input')) })
        await p.waitForTimeout(300)
        assert.ok(await p.evaluate(() => NX.canh.every(o => o.morphTargetInfluences[0] === 1)))
      }
      assert.ok(await p.evaluate(() => [...NX.mats].every(m => m.map && (m.userData.key === 'E' || (m.normalMap && m.roughnessMap)))), 'có vật liệu không vân')
      const [d] = await Promise.all([p.waitForEvent('download'), p.click('#snap')])
      const png = fs.statSync(await d.path()).size
      assert.ok(png > 300000, 'ảnh lưu rỗng ' + png)
      console.log('Lưu PNG', (png / 1e6).toFixed(2), 'MB; nhịp khi chạy', nhip.toFixed(0), 'khung/giây')
      await p.setViewportSize({ width: 400, height: 780 })
      await p.waitForTimeout(500)
      await chup('dt')
    }
    assert.deepEqual(err, [])
    assert.deepEqual(net, [])
    console.log('Đạt:', viec, '| không gọi mạng, không lỗi console')
  } finally {
    await b.close()
  }
}
chinh().catch(e => { console.error(String(e.message).slice(0, 1500)); process.exitCode = 1 })
