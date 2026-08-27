import React, { useEffect, useState } from "react";
import { PageHeader } from "./Pengumuman";
import { Image as ImageIcon, X } from "lucide-react";
import { galeriAPI } from "../lib/api";

const Galeri = () => {
  const [items, setItems] = useState([]);
  const [preview, setPreview] = useState(null);
  useEffect(() => { galeriAPI.list().then(setItems).catch(() => {}); }, []);
  return (
    <div>
      <PageHeader title="Galeri" subtitle="Dokumentasi kegiatan warga" icon={ImageIcon} />
      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-3">
        {items.map((g) => (
          <button key={g.id} onClick={() => setPreview(g)} className="group relative overflow-hidden rounded-xl aspect-square bg-slate-100 shadow-sm">
            <img src={g.url} alt={g.title} className="absolute inset-0 w-full h-full object-cover transition duration-300 group-hover:scale-110" />
            <div className="absolute inset-0 bg-gradient-to-t from-black/70 to-transparent opacity-0 group-hover:opacity-100 transition" />
            <div className="absolute bottom-0 left-0 right-0 p-3 text-left text-white opacity-0 group-hover:opacity-100 transition">
              <div className="font-semibold text-sm">{g.title}</div>
              <div className="text-xs opacity-80">{g.date}</div>
            </div>
          </button>
        ))}
      </div>
      {preview && (
        <div className="fixed inset-0 z-50 bg-black/80 grid place-items-center p-4" onClick={() => setPreview(null)}>
          <button className="absolute top-4 right-4 text-white/80 hover:text-white" onClick={() => setPreview(null)}><X className="h-6 w-6" /></button>
          <img src={preview.url} alt={preview.title} className="max-h-[85vh] max-w-full rounded-xl" />
        </div>
      )}
    </div>
  );
};
export default Galeri;
