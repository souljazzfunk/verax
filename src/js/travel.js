import summerTaxi from '../../assets/art/scenes/ru_svo_exit/taxi.svg';
// Full-frame interludes. Keep the HUD's final destination hidden until the room appears.
const repeat = (n, fn) => Array.from({ length: n }, (_, i) => fn(i)).join('');

function windowView(night, cruise) {
  const sky = night ? ['#060c20', '#253560', '#e79179'] : ['#22577f', '#71cedb', '#ffdfad'];
  return `<defs>
    <linearGradient id="sky" x2="0" y2="1"><stop stop-color="${sky[0]}"/><stop offset=".83" stop-color="${sky[1]}"/><stop offset="1" stop-color="${sky[2]}"/></linearGradient>
    <linearGradient id="alloy" x2=".2" y2="1"><stop stop-color="#fffde6"/><stop offset=".52" stop-color="#9cbace"/><stop offset="1" stop-color="#384160"/></linearGradient>
    <linearGradient id="sea" x2="0" y2="1"><stop stop-color="#346285"/><stop offset="1" stop-color="#082b4e"/></linearGradient>
    <linearGradient id="rim"><stop stop-color="#070d1e"/><stop offset=".5" stop-color="#62728e"/><stop offset=".9" stop-color="#20273d"/><stop offset="1" stop-color="#080f1e"/></linearGradient>
    <clipPath id="glass"><rect x="177" y="-90" width="1190" height="1160" rx="360"/></clipPath>
    </defs><rect width="1600" height="900" fill="#080e20"/>
    <rect x="150" y="-116" width="1244" height="1212" rx="390" fill="#050c18" stroke="url(#rim)" stroke-width="64"/>
    <g clip-path="url(#glass)">
    <rect width="1600" height="405" fill="url(#sky)"/>
    <rect y="405" width="1600" height="500" fill="url(#sea)"/>
    ${night ? repeat(117,i=>`<circle cx="${(i*271)%1487}" cy="${(i*i*97)%343}" r="${i%3*.6+.5}" fill="#fff" opacity=".6"/>`) :
      cruise ? repeat(115,i=>`<ellipse cx="${i*183%1490}" cy="${430+i*57%374}" rx="${55+i%7*12}" ry="${14+i%6*4}" fill="#ecf8ff" opacity=".47"/>`) :
      `<path fill="#1d6f70" stroke="#8fe3d8" stroke-width="7" d="M230 550l87-32 124-9 64-25 135-24 139 15 80-12 103 28-157 30-51 52-105-8-123 43-114-26-92 9Z"/>
      <path fill="#194559" d="M311 540l131-35 68-27 85 20 82-48 111 42-120 24-111 48-68-17-64 11Z"/>
      ${repeat(52,i=>`<path d="M${313+i*137%450} ${543+i*181%32}l21-3" stroke="#ffdcb1" opacity=".6" stroke-width="3"/>`)}`}
    ${repeat(night?105:28,i=>`<ellipse cx="${i*329%1471}" cy="${391+(i*103%356)}" rx="${40+i%6*19}" ry="${7+i%5*4}" fill="${night?'#657997':'#f4faf2'}" opacity=".17"/>`)}
    <g opacity="${night?.64:1}">
    <path d="M1400 721L627 345 560 232 603 244 708 332 1400 518Z" fill="url(#alloy)"/>
    <path d="M560 232l43 12 105 88-81 13Z" fill="#88354b"/>
    <path d="M638 345l749 281M998 418l75 139M1150 456l92 175" stroke="#2c4861" stroke-width="3" fill="none"/>
    <path d="M725 390l675 323v28Z" fill="#293750"/>
    </g><circle cx="630" cy="342" r="7" fill="#ffe9d1"/><path d="M253 0l416 900h49L308 0Z" fill="#fff" opacity=".045"/></g>`;
}

function kowloon() {
  return `<defs><linearGradient id="harbour" x2="0" y2="1"><stop stop-color="#14224c"/><stop offset=".53" stop-color="#c0688a"/><stop offset="1" stop-color="#1e2345"/></linearGradient></defs>
    <rect width="1600" height="900" fill="url(#harbour)"/>
    <path d="M0 323L260 260 369 294 576 213 758 277 987 230 1321 331 1600 292V550H0Z" fill="#3c345b"/>
    ${repeat(39,i=>{
      const x=i*42, y=195+(i*113%207);
      return `<rect x="${x}" y="${y}" width="49" height="470" fill="${['#222242','#413052','#1e2c4c'][i%3]}"/>
      ${repeat(25,j=>`<rect x="${x+6+(j%3)*13}" y="${y+13+Math.floor(j/3)*20}" width="7" height="9" fill="${(i*17+j*7)%5<2?'#ffd698':'#68b6d2'}" opacity="${.2+(i*j%7)*.11}"/>`)}`;
    })}
    <path d="M0 103l400 123 237 285L0 820ZM1600 62L1060 266 828 511l772 280Z" fill="#10162b"/>
    ${repeat(11,i=>{
      const x=75+i*44,y=175+i*24,c=['#ff5e83','#66e6ee','#ffd387'][i%3];
      return `<g transform="translate(${x} ${y}) scale(${1-i*.07})"><rect width="59" height="175" fill="#34172b" stroke="${c}" stroke-width="6"/>
      ${repeat(4,j=>`<path d="M13 ${20+39*j}h32v22H13zM21 ${30+39*j}h20" stroke="${c}" fill="none" stroke-width="4"/>`)}</g>`;
    })}
    <path d="M0 616L643 504H845L1600 621V900H0Z" fill="#20253c"/>
    ${repeat(30,i=>`<path d="M${350+i*26} 531l${(i-15)*25} 294" stroke="${i%2?'#ff6478':'#59ceff'}" stroke-width="${3+i%7}" opacity=".24"/>`)}
    <path d="M0 0H1600V190Q806 14 0 132ZM0 725Q712 602 1600 705V900H0Z" fill="#070c18"/>
    <rect x="621" y="55" width="335" height="99" rx="28" fill="#080b14"/><rect x="639" y="70" width="300" height="64" rx="16" fill="#344057"/>
    <path d="M250 665l15-81 41-25 43-70h162l50 73 35 20 7 83Z" fill="#ab2747"/>
    <path d="M332 552l30-52h140l34 52Z" fill="#141831"/>
    <path d="M263 594h88v29h-88M503 594h88v29h-88" fill="#ff996d"/><rect x="383" y="611" width="92" height="28" fill="#ffdf88"/>`;
}

export function showTravelView(id) {
  document.getElementById('journey')?.remove();
  if (!id) return;
  const el = document.createElement('div');
  el.id = 'journey';
  el.setAttribute('aria-hidden', 'true');
  if (id === 'summerTaxi') {
    el.className = 'summer-taxi';
    el.innerHTML = summerTaxi;
  } else el.innerHTML = `<svg width="100%" height="100%" viewBox="0 0 1600 900" preserveAspectRatio="xMidYMid slice">${id === 'kowloon' ? kowloon() : windowView(id === 'night', id === 'cruise')}</svg>`;
  document.getElementById('scene').append(el);
}
