// Chép font (OFL) + nhạc/SFX (nếu đã giải khóa) từ studio/assets vào public/ để Remotion dùng staticFile()
import {cpSync, existsSync, mkdirSync} from 'node:fs';
const goc = new URL('../../assets/', import.meta.url);
mkdirSync('public/fonts', {recursive: true});
cpSync(new URL('fonts/', goc), 'public/fonts', {recursive: true});
for (const d of ['music', 'sfx']) if (existsSync(new URL(d + '/', goc))) cpSync(new URL(d + '/', goc), 'public/' + d, {recursive: true});
console.log('chuan-bi: xong');
