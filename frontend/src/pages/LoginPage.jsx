import React, { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useApp } from "../context/AppContext";
import { Button } from "../components/ui/button";
import { Input } from "../components/ui/input";
import { Label } from "../components/ui/label";
import { Card, CardContent } from "../components/ui/card";
import { Eye, EyeOff, Loader2, ShieldCheck, Users, Sparkles } from "lucide-react";
import { toast } from "sonner";
import WIBClock from "../components/WIBClock";

const LoginPage = () => {
  const { login, theme } = useApp();
  const nav = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [show, setShow] = useState(false);
  const [loading, setLoading] = useState(false);

  const handleSubmit = (e) => {
    e.preventDefault();
    setLoading(true);
    setTimeout(() => {
      const res = login(email.trim(), password);
      setLoading(false);
      if (res.ok) {
        toast.success(`Selamat datang, ${res.user.name}!`);
        nav("/");
      } else {
        toast.error(res.error);
      }
    }, 500);
  };

  const quickFill = (mail, pass) => { setEmail(mail); setPassword(pass); };

  return (
    <div className="min-h-screen login-bg pattern-bg flex flex-col">
      <div className="max-w-6xl mx-auto w-full px-4 py-6 flex items-center justify-between">
        <div className="flex items-center gap-3">
          <img src={theme.logo} alt="logo" className="h-12 w-12 rounded-full shadow-md object-cover" />
          <div>
            <div className="font-bold text-emerald-800 leading-tight">{theme.appName}</div>
            <div className="text-xs text-amber-600 font-semibold tracking-widest">{theme.appTagline}</div>
          </div>
        </div>
        <WIBClock compact />
      </div>

      <div className="flex-1 grid lg:grid-cols-2 gap-8 items-center max-w-6xl mx-auto w-full px-4 py-8">
        <div className="hidden lg:block">
          <div className="inline-flex items-center gap-2 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-100 px-3 py-1 text-xs font-semibold mb-5">
            <Sparkles className="h-3.5 w-3.5" /> Versi Terbaik & Terlengkap
          </div>
          <h1 className="text-4xl xl:text-5xl font-extrabold text-slate-800 leading-tight" style={{ fontFamily: "Poppins, sans-serif" }}>
            Kelola Administrasi <span className="brand-text">Warga DM Residence</span><br />
            <span className="text-amber-500">lebih mudah</span> & transparan.
          </h1>
          <p className="mt-4 text-slate-600 leading-relaxed max-w-lg">{theme.welcomeText}</p>

          <div className="mt-8 grid grid-cols-2 gap-3 max-w-md">
            <div className="rounded-xl bg-white/80 border border-emerald-100 p-4">
              <ShieldCheck className="h-6 w-6 brand-text mb-2" />
              <div className="font-semibold text-slate-800 text-sm">Panel Super Admin</div>
              <div className="text-xs text-slate-500">Logo, tema, header & pengguna</div>
            </div>
            <div className="rounded-xl bg-white/80 border border-emerald-100 p-4">
              <Users className="h-6 w-6 brand-text mb-2" />
              <div className="font-semibold text-slate-800 text-sm">Multi Role</div>
              <div className="text-xs text-slate-500">Warga, Admin & Super Admin</div>
            </div>
          </div>
        </div>

        <Card className="shadow-2xl border-emerald-100/60 backdrop-blur bg-white/95">
          <CardContent className="p-8">
            <div className="text-center mb-6">
              <img src={theme.logo} alt="logo" className="h-20 w-20 rounded-full mx-auto mb-3 shadow-lg object-cover" />
              <h2 className="text-2xl font-bold text-slate-800" style={{ fontFamily: "Poppins, sans-serif" }}>Selamat Datang</h2>
              <p className="text-sm text-slate-500">Masuk untuk mengakses akun Anda</p>
            </div>

            <form onSubmit={handleSubmit} className="space-y-4">
              <div>
                <Label htmlFor="email" className="text-slate-700">Email</Label>
                <Input id="email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} placeholder="nama@dmr.id" required className="mt-1 h-11" />
              </div>
              <div>
                <div className="flex items-center justify-between">
                  <Label htmlFor="password" className="text-slate-700">Password</Label>
                  <button type="button" className="text-xs brand-text hover:underline">Lupa password?</button>
                </div>
                <div className="relative mt-1">
                  <Input id="password" type={show ? "text" : "password"} value={password} onChange={(e) => setPassword(e.target.value)} placeholder="••••••••" required className="h-11 pr-10" />
                  <button type="button" onClick={() => setShow(!show)} className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600">
                    {show ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                  </button>
                </div>
              </div>
              <Button type="submit" disabled={loading} className="w-full h-11 brand-btn text-white font-semibold">
                {loading ? <><Loader2 className="h-4 w-4 animate-spin mr-2" />Memproses...</> : "Masuk"}
              </Button>
            </form>

            <div className="mt-6 border-t border-slate-100 pt-4">
              <div className="text-xs text-slate-500 mb-2 text-center">Akun Demo (klik untuk isi otomatis):</div>
              <div className="grid grid-cols-3 gap-2">
                <button onClick={() => quickFill("superadmin@dmr.id", "admin123")} className="text-xs rounded-lg border border-emerald-200 bg-emerald-50 hover:bg-emerald-100 py-2 px-1 text-emerald-800 font-semibold transition">Super Admin</button>
                <button onClick={() => quickFill("ketua@dmr.id", "ketua123")} className="text-xs rounded-lg border border-amber-200 bg-amber-50 hover:bg-amber-100 py-2 px-1 text-amber-800 font-semibold transition">Admin RT</button>
                <button onClick={() => quickFill("budi@dmr.id", "warga123")} className="text-xs rounded-lg border border-slate-200 bg-slate-50 hover:bg-slate-100 py-2 px-1 text-slate-700 font-semibold transition">Warga</button>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      <div className="text-center text-xs text-slate-500 py-4">© {new Date().getFullYear()} {theme.appName} — {theme.appTagline}</div>
    </div>
  );
};

export default LoginPage;
