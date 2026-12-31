"""Trainz 22 DLSS & Frame Generation Enabler | Steam build 143832"""
import os, sys, hashlib, zipfile, subprocess, stat, datetime, runpy
from pathlib import Path
HERE=Path(__file__).resolve().parent
ZIP='MFGUnlocker-v1.8.2.zip'
ZSHA='b8cd74e4aed75478e0a93e81e66c26fcb3e4ee22ea4533e3d95df4b2f16c1a35'
COMBO='53d09f4e7c38dd740b12018541e1f0f602e3312c1ae0cf8d780f99bb29fd6bf9'
CHILD='5d1fa818dc250c0a2c5140694151f9fdd5ceccb797d558c7490b0137bc8bd309'
BASE='b61d7f8441a369b2b2c795b73ed4a17d2ca379ed26ab48f45bd31c50a442089a'
MOD='04b403af6f51c5d4babe5abaaf014de7e84dcd382e1569d0ed16c5e8e1d1d668'
HELPER='@HELPER@'
def check(ok,msg):
    if not ok: raise ValueError(msg)
def sha(data):
    return hashlib.sha256(data).hexdigest()
def read(path,expected):
    data=path.read_bytes()
    check(sha(data)==expected, f'Versi/hash berbeda: {path.name} SHA256={sha(data)}')
    return data
def candidate(original):
    check(sha(original)==BASE,'Butuh WINMM.dll asli MFG 1.8.2.67')
    data=bytearray(original)
    # Exact v1.8.2.67 import metadata. Leave .text and all resources untouched.
    for offset,hexdata in (
        (0x9D3328,'a02b9d00000000000000000010349d00d0b66600a0459d000000000000000000b0459d0000b86600d82c9d00000000000000000010349d0008b86600d0249d0000000000000000002c349d0000b06600e0249d0000000000000000002c419d0010b066000000000000000000000000000000000000000000c0459d0000000000000000000000000054525332324f776e65722e646c6c00000000545253323243726561746542726964676557696e646f7700'),
        (0x9D1AD0,'0000000000000000'),
        (0x260,'da953600'),
        (0x1B8,'28459d0078000000'),
        (0x180,'5f463301'),
    ):
        block=bytes.fromhex(hexdata)
        data[offset:offset+len(block)]=block
    check(sha(data)==MOD,'Verifikasi hasil gagal')
    return data
STREAM={'RTXMFG-Streamline/sl.interposer.dll': '8c87c9499461da561edd529aa9bf7831d67d7b94ebb1c1a5ed54ef4934e1ea4c', 'RTXMFG-Streamline/LICENSE-Streamline.txt': '7b6f23e7d6f3ad6292f9308d2b42cdc3d82ae4e9b2abb55f230279d83bedd43d', 'RTXMFG-Streamline/Streamline-3rd-party-licenses.md': 'cb251639994465f31d2178c16acedf1ff4f9cef1c370a09782ed36d4c86c1dca'}
CFG='MFG-Unlocker/RTX40MFG-UI.ini'
INI=b'[SceneFeed]\r\nEnabled=1\r\nForce=1\r\nBridgeD3D11=1\r\nDlss=0\r\nDlssMode=dlaa\r\nJitter=0\r\n'
MARK='TRS22-Community-1.txt'
TAG=b'TRS22 Platinum 143832 - Community Test 1\r\n'
EXPECTED={**STREAM,'TRS22Owner.dll':HELPER,MARK:sha(TAG),'WINMM.dll':COMBO}
def payload():
    import io
    data=acquire()
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        b=z.read('MFGUnlocker.dll')
        patched=candidate(b)
        # Carry forward the previously tested TRS22 child-window exception.
        child=bytearray(b)
        child[0x1cfafd:0x1cfb03]=bytes.fromhex('660f1f440000')
        check(sha(child)==CHILD,'ChildWindow tidak cocok')
        patched[0x1cfafd:0x1cfb03]=child[0x1cfafd:0x1cfb03]
        files={k:z.read('Only for games without DLSS/'+k) for k in STREAM}
    files.update({CFG:INI,'TRS22Owner.dll':read(HERE/'TRS22Owner.dll',HELPER),MARK:TAG,'WINMM.dll':patched})
    for name,h in EXPECTED.items():check(sha(files[name])==h,'Isi tidak cocok '+name)
    return files
def plain(p):
    st=p.lstat()
    check(not (stat.S_ISLNK(st.st_mode) or getattr(st,'st_file_attributes',0)&0x400),'Tautan/junction ditemukan '+str(p))
def validate(root):
    check(root.is_absolute() and root.is_dir() and (root/'TRS22.exe').is_file(),'Pilih folder berisi TRS22.exe')
    plain(root);plain(root/'TRS22.exe')
    check(not HERE.is_relative_to(root.resolve()),'Ekstrak paket di luar folder Trainz')
def closed():
    tasks=subprocess.check_output([str(Path(os.environ['SystemRoot'])/'System32/tasklist.exe'),'/FI','IMAGENAME eq TRS22.exe','/FO','CSV','/NH'])
    check(b'trs22.exe' not in tasks.lower(),'Tutup game dan launcher Trainz dahulu')
def clean(root):
    forbidden={'winmm.dll','trs22owner.dll','dxgi.dll','dinput8.dll','version.dll','d3d11.dll',
               'mfgunlocker.dll','mfg-unlocker','rtxmfg-streamline','trs22-mfg-143832.state',MARK.lower()}
    found=sorted(p.name for p in root.iterdir() if p.name.lower() in forbidden)
    check(not found,'Ada file atau folder lama. Tidak ditimpa. Periksa '+', '.join(found))
def inspect(root):
    for n,h in EXPECTED.items():
        p=root/n
        if p.parent!=root:plain(p.parent)
        plain(p); read(p,h)
    print('File inti Community cocok. Ini belum menguji FG.')
def install(root,files):
    clean(root); closed()
    created=[]
    try:
        for d in ('MFG-Unlocker','RTXMFG-Streamline'):
            (root/d).mkdir();created.append(root/d)
        for n,data in files.items():
            p=root/n
            plain(p.parent)
            with p.open('xb') as f:
                created.append(p)
                f.write(data)
            read(p,sha(data))
        inspect(root)
    except BaseException:
        for p in reversed(created):
            try:
                if p.is_dir():p.rmdir()
                else:p.unlink()
            except OSError:print('Periksa sisa pemasangan',p)
        raise
    print('TERPASANG. Mulai windowed dan ikuti petunjuk di installer.')
import re, time, urllib.request
URL='https://github.com/dashdogy/MFG-Unlocker/releases/download/v1.8.2/'+ZIP
GAME='Trainz Railroad Simulator 2022'
def known(root):
    # PE timestamp observed on the Steam 143832 test machine, not a signature.
    with (root/'TRS22.exe').open('rb') as f:
        head=f.read(64)
        if len(head)!=64 or head[:2]!=b'MZ':return False
        f.seek(int.from_bytes(head[60:64],'little'))
        h=f.read(12)
        return len(h)==12 and h[:6]==b'PE\0\0\x64\x86' and int.from_bytes(h[8:12],'little')==0x6B07B8E1
def acquire():
    progress(33,"Menghubungi GitHub untuk MFG Unlocker")
    local=HERE/ZIP
    if local.exists():
        print('      Menggunakan ZIP lokal. Memeriksa SHA-256...')
        return read(local,ZSHA)
    print('      Sumber',URL)
    for trial in range(1,4):
        try:
            with urllib.request.urlopen(URL,timeout=45) as response:
                check(response.geturl().startswith('https://'),'Unduhan bukan HTTPS')
                data=bytearray()
                while True:
                    block=response.read(128*1024)
                    if not block:break
                    data.extend(block)
                    progress(33+len(data)*30//7198261,"Mengunduh MFG %d%%"%(100*len(data)//7198261))
                    check(len(data)<=7198261,'Ukuran paket tidak cocok')
                    print(f'\r      MFG Unlocker 1.8.2  {len(data)*100//7198261:3d}%   {len(data):,} B',end='',flush=True)
            print()
            if len(data)!=7198261:raise OSError('Unduhan tidak lengkap')
            check(sha(data)==ZSHA,'SHA-256 MFG berbeda. Tidak dipasang.')
            print('      SHA-256 MFG cocok.')
            return bytes(data)
        except OSError as ex:
            print(f'\n      Koneksi {trial}/3 gagal. {ex}')
            if trial==3:raise
            time.sleep(trial*2)
def progress(n,label):
    try:
        (HERE/'stage.txt').write_text(str(n)+' '+label,encoding='ascii')
    except OSError:pass
def gpu():
    print('GPU dan driver:')
    for p in (Path(os.environ['SystemRoot'])/'System32/nvidia-smi.exe',
              Path(os.environ.get('ProgramW6432',r'C:\Program Files'))/'NVIDIA Corporation/NVSMI/nvidia-smi.exe'):
        if not p.is_file():continue
        try:
            rows=subprocess.check_output([str(p),'--query-gpu=name,driver_version','--format=csv,noheader'],timeout=8,stderr=subprocess.DEVNULL).decode(errors='replace').strip()
            if rows:
                print(rows);return
        except (OSError,subprocess.SubprocessError):pass
    try:
        ps=Path(os.environ['SystemRoot'])/'System32/WindowsPowerShell/v1.0/powershell.exe'
        rows=subprocess.check_output([str(ps),'-NoProfile','-NonInteractive','-Command','Get-CimInstance Win32_VideoController | Select-Object Name, DriverVersion | Format-Table -AutoSize | Out-String'],timeout=12,stderr=subprocess.DEVNULL).decode(errors='replace').strip()
        print(rows or 'GPU tidak terdeteksi.')
        if 'nvidia' not in rows.lower():print('NVIDIA belum terdeteksi. Periksa kompatibilitas sebelum memasang.')
    except (OSError,subprocess.SubprocessError):print('Data GPU tidak tersedia. Periksa driver secara manual.')
def apply(root,mode,ask=input):
    validate(root)
    check(mode in ('install','repair','remove'),'Tindakan tidak dikenal')
    closed()
    print('Trainz:',root)
    m=runpy.run_path(str(HERE/'manage.py'));m['init'](globals())
    if mode=='remove':
        progress(45,'Memeriksa file yang akan dilepas')
        m['manage'](root,'remove');return
    if mode=='install':clean(root)
    else:m['recognised'](root,m['inventory'](root),partial=True)
    if not known(root):
        progress(29,'Konfirmasi build di jendela CMD')
        check(ask('Ciri EXE berbeda. Jika launcher Platinum Steam menunjukkan 143832, ketik 143832 > ').strip()=='143832','Dibatalkan')
    files=payload()
    progress(68,'Memeriksa paket dan folder game')
    validate(root)
    if mode=='repair':m['manage'](root,'upgrade',files)
    else:
        progress(80,'Memasang dan memeriksa file')
        install(root,files)
def main():
    check(os.name=='nt' and sys.flags.isolated and sys.version_info>=(3,10),'Jalankan installer di Windows x64')
    mode=sys.argv[1]
    progress(23,'Memeriksa GPU dan driver')
    gpu()
    raw=(HERE/'target.txt').read_text(encoding='utf-16-le').lstrip(chr(0xfeff))
    check(raw and not raw.startswith(chr(92)*2),'Pilih folder lokal')
    apply(Path(raw),mode)
if __name__=='__main__':
    try:
        main()
        progress(100,'Selesai')
    except KeyboardInterrupt:print('Dibatalkan.');sys.exit(1)
    except Exception as e:
        print('STOP.',e)
        (HERE/'error.txt').write_bytes(str(e)[:270].encode('utf-16-le'))
        sys.exit(1)
