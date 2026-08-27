import React, { useEffect, useState } from "react";
import { Clock } from "lucide-react";

const pad = (n) => String(n).padStart(2, "0");

const hariID = ["Minggu", "Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu"];
const bulanID = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"];

export const getWIBDate = () => {
  // Convert current time to Asia/Jakarta (UTC+7)
  const now = new Date();
  const utc = now.getTime() + now.getTimezoneOffset() * 60000;
  return new Date(utc + 7 * 3600000);
};

const WIBClock = ({ compact = false, className = "" }) => {
  const [now, setNow] = useState(getWIBDate());
  useEffect(() => {
    const t = setInterval(() => setNow(getWIBDate()), 1000);
    return () => clearInterval(t);
  }, []);

  const jam = `${pad(now.getUTCHours())}:${pad(now.getUTCMinutes())}:${pad(now.getUTCSeconds())}`;
  const tanggal = `${hariID[now.getUTCDay()]}, ${now.getUTCDate()} ${bulanID[now.getUTCMonth()]} ${now.getUTCFullYear()}`;

  if (compact) {
    return (
      <div className={`flex items-center gap-2 text-sm text-emerald-800 ${className}`}>
        <Clock className="h-4 w-4" />
        <span className="font-semibold tabular-nums">{jam}</span>
        <span className="text-xs text-slate-500 hidden md:inline">WIB</span>
      </div>
    );
  }

  return (
    <div className={`rounded-xl bg-white/70 backdrop-blur border border-emerald-100 px-4 py-3 flex items-center gap-3 ${className}`}>
      <div className="h-10 w-10 rounded-lg brand-gradient text-white grid place-items-center shadow-md">
        <Clock className="h-5 w-5" />
      </div>
      <div className="leading-tight">
        <div className="text-xs uppercase tracking-wide text-slate-500">Waktu Indonesia Barat</div>
        <div className="text-lg font-bold tabular-nums text-slate-800">{jam} <span className="text-xs font-medium text-emerald-700">WIB</span></div>
        <div className="text-xs text-slate-600">{tanggal}</div>
      </div>
    </div>
  );
};

export default WIBClock;
