// Thư mục node_modules có three và playwright-core: biến LEMO trỏ tới lemo-opuscar đã cài deps, hoặc vendor/lemo-opuscar ở một thư mục cha của dự án.
const path = require('path'), fs = require('fs')
let r = process.env.LEMO, d = __dirname
while (!r) {
  if (fs.existsSync(d + '/vendor/lemo-opuscar/node_modules/playwright-core')) r = d + '/vendor/lemo-opuscar'
  else if (d === path.dirname(d)) throw Error('không thấy vendor/lemo-opuscar/node_modules ở thư mục cha nào; đặt biến LEMO')
  else d = path.dirname(d)
}
module.exports = r + '/node_modules/'
