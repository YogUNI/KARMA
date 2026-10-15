import { useState, useEffect, useRef } from 'react';

// Jumlah lipatan kain per sisi gorden. Makin banyak makin halus, tapi makin berat dirender.
const FOLDS = 12;

// Urutan waktu (ms) sejak splash dipasang
const OPEN_AT = 1850; // gorden mulai ditarik ke samping
const FINISH_AT = 3300; // splash dilepas dari DOM setelah panel keluar layar

// Path tepi bawah valance berbentuk lengkung bergelombang (scallop)
const SCALLOPS = 14;
const scallopPath = (() => {
  const w = 100 / SCALLOPS;
  let d = 'M0 0 H100 V4';
  for (let k = SCALLOPS; k > 0; k -= 1) {
    const x = k * w;
    d += ` Q${(x - w / 2).toFixed(2)} 11 ${(x - w).toFixed(2)} 4`;
  }
  return `${d} Z`;
})();

/**
 * Satu sisi gorden. Lipatan ke-0 menempel di tepi luar layar,
 * lipatan ke-(FOLDS-1) adalah tepi yang bertemu di tengah panggung.
 */
function DrapePanel({ side, stage }) {
  const dir = side === 'left' ? -1 : 1;
  const pitch = 100 / FOLDS;

  return (
    <div
      className={`drape-panel absolute inset-y-0 ${side === 'left' ? 'left-0' : 'right-0'} w-1/2 ${
        stage === 'opening' ? 'is-exiting' : ''
      }`}
      style={{ '--dir': dir }}
    >
      {Array.from({ length: FOLDS }, (_, i) => {
        const isLeading = i === FOLDS - 1;
        return (
          <div
            key={i}
            className={`drape-fold ${stage === 'opening' ? 'is-opening' : 'is-closing'}`}
            style={{
              [side]: `${i * pitch}%`,
              width: `${pitch}%`,
              zIndex: i,
              transformOrigin: side === 'left' ? '0% 0%' : '100% 0%',
              '--i': i,
              '--t': i / (FOLDS - 1),
              // Tepi tengah ditarik lebih dulu, lipatan luar menyusul
              '--d': `${(FOLDS - 1 - i) * 0.02}s`,
              // Fase angin bergeser per lipatan; kedua sisi simetris supaya tepi tengah berayun bersama
              '--ph': `${-(i * 0.22)}s`,
            }}
          >
            <div
              className="drape-fold-fabric"
              style={isLeading ? { [side === 'left' ? 'right' : 'left']: '-20%' } : undefined}
            >
              {isLeading && side === 'right' && (
                <span
                  className={`absolute inset-y-0 ${side === 'left' ? 'right-0' : 'left-0'} w-[5px] bg-gradient-to-b from-[#8a6e24] via-[#d6aa55] to-[#8a6e24]`}
                />
              )}
            </div>
          </div>
        );
      })}
    </div>
  );
}

/**
 * SplashScreen — gorden panggung beludru.
 * Masuk: lipatan menyebar dari sisi lalu menutup, bagian bawah kain telat dan berayun.
 * Diam: lipatan berayun tertiup angin dengan fase merambat.
 * Keluar: lipatan ditarik dan menumpuk di sisi, lalu panel meluncur keluar ke landing page.
 */
export default function SplashScreen({ onFinish }) {
  const [stage, setStage] = useState('closed'); // 'closed' | 'opening'
  const onFinishRef = useRef(onFinish);
  onFinishRef.current = onFinish;

  // Jadwal dikunci sekali saat mount. Home render ulang terus (animasi typewriter),
  // jadi onFinish tidak boleh jadi dependency atau timer akan ter-reset.
  useEffect(() => {
    const openTimer = setTimeout(() => setStage('opening'), OPEN_AT);
    const finishTimer = setTimeout(() => onFinishRef.current?.(), FINISH_AT);
    return () => {
      clearTimeout(openTimer);
      clearTimeout(finishTimer);
    };
  }, []);

  const isOpening = stage === 'opening';

  return (
    <div className="fixed inset-0 z-[100000] overflow-hidden select-none pointer-events-none" aria-hidden="true">
      {/* Latar panggung gelap, hanya terlihat sebelum gorden menutup penuh */}
      <div className="drape-backdrop absolute inset-0 bg-[radial-gradient(ellipse_at_50%_40%,#0c1a3a_0%,#020617_70%)]" />

      <DrapePanel side="left" stage={stage} />
      <DrapePanel side="right" stage={stage} />

      {/* Valance: kain penutup atas yang menyembunyikan rel gorden */}
      <div
        className={`drape-valance absolute top-0 inset-x-0 z-20 ${isOpening ? 'is-exiting' : ''}`}
        style={{ height: 'clamp(44px, 8vh, 84px)' }}
      >
        <div
          className="absolute inset-0"
          style={{
            background:
              'linear-gradient(180deg, rgba(0,0,0,0.5), rgba(0,0,0,0) 60%), repeating-linear-gradient(90deg, #06102a 0px, #0f2557 28px, #1a3a7a 36px, #0a1940 60px, #06102a 72px)',
          }}
        />
        <svg
          className="absolute left-0 w-full"
          style={{ top: '100%', height: 'clamp(14px, 2.4vh, 26px)', marginTop: '-1px' }}
          viewBox="0 0 100 11"
          preserveAspectRatio="none"
        >
          <path d={scallopPath} fill="#0c1d4a" stroke="#d6aa55" strokeWidth="1.4" vectorEffect="non-scaling-stroke" />
        </svg>
      </div>

      {/* Lampu sorot lembut ke tengah panggung */}
      <div
        className={`absolute inset-0 z-[25] bg-[radial-gradient(ellipse_38%_45%_at_50%_52%,rgba(180,200,255,0.12),transparent_70%)] transition-opacity duration-500 ${
          isOpening ? 'opacity-0' : 'opacity-100'
        }`}
      />

      {/* Identitas di depan gorden */}
      <div
        className={`absolute inset-0 z-30 flex flex-col items-center justify-center px-6 ${
          isOpening ? 'animate-curtain-content-fade' : ''
        }`}
      >
        <div className="relative mb-6 opacity-0 animate-[flutterHeroSpringEntrance_0.9s_cubic-bezier(0.16,1,0.3,1)_0.55s_forwards]">
          <div className="flex items-center gap-4 px-6 py-4 rounded-2xl bg-[#040a1e]/85 border border-[#d6aa55]/40 shadow-[0_24px_60px_rgba(0,0,0,0.65)]">
            <img src="/logo.png" alt="Logo KARMA" className="w-11 h-11 object-contain" />
            <div className="w-px h-8 bg-[#d6aa55]/40" />
            <img src="/logo_mercubuana.png" alt="Logo UMB" className="w-11 h-11 object-contain" />
          </div>
        </div>

        <div className="opacity-0 animate-[flutterElementStagger_0.7s_cubic-bezier(0.16,1,0.3,1)_0.75s_forwards] text-center space-y-1.5">
          <h1 className="font-heading font-black text-3xl sm:text-4xl tracking-tight text-white drop-shadow-[0_4px_16px_rgba(0,0,0,0.7)]">
            KARMA<span className="text-[#e6c172] font-light">.</span>
          </h1>
          <p className="text-xs sm:text-sm text-[#f3e3c3]/85 max-w-[290px] drop-shadow-[0_2px_8px_rgba(0,0,0,0.8)]">
            Keluhan Akademik &amp; Respons Mahasiswa Otomatis
          </p>
          <p className="pt-1 text-[10px] sm:text-[11px] font-mono uppercase tracking-[0.25em] text-[#e6c172]/80">
            Universitas Mercu Buana
          </p>
        </div>
      </div>
    </div>
  );
}
