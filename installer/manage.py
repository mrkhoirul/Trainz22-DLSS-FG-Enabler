"""Versioned snapshots of the fixed TRS22 Combo file set only."""
import json, shutil, tempfile, uuid
from contextlib import contextmanager
from pathlib import Path
from datetime import datetime
STATE='TRS22-MFG-143832.state'
CONFIG='MFG-Unlocker'
STREAMDIR='RTXMFG-Streamline'
HELP='TRS22Owner.dll'
MAIN='WINMM.dll'
VAULT='TRS22-Combo-Backups'
def init(api):
    global expected,mark,plain,check,sha,closed,progress
    expected,mark,plain,check,sha,closed,progress=[api[k] for k in ('EXPECTED','MARK','plain','check','sha','closed','progress')]
def names():
    return (CONFIG,STREAMDIR,STATE,mark,HELP,MAIN)
def exists(p):
    try:plain(p);return True
    except FileNotFoundError:return False
def inventory(root):
    files={}
    def visit(p):
        plain(p)
        if p.is_dir():
            files[p.relative_to(root).as_posix()+'/']='dir'
            for item in p.iterdir():visit(item)
        else:
            check(p.is_file(),'Berkas bukan file biasa')
            import hashlib
            h=hashlib.sha256()
            with p.open('rb') as src:
                for chunk in iter(lambda:src.read(1048576),b''):h.update(chunk)
            files[p.relative_to(root).as_posix()]=h.hexdigest()
    for n in names():
        if exists(root/n):visit(root/n)
    return files
def recognised(path,listing,partial=False):
    # Compare historical builds only for recognition. Backup hashes remain exact.
    if listing.get(HELP) in {
        "51c9306a54d6e70bc6946df574a4a503d2e35d069f3b6bcda49eeb20250b5170",
        "5d6dd9591e88a535dc914b8db8835cb3b9a10970b9e69fac4a28ce20a379f627",
    }:
        listing = {**listing, HELP:expected[HELP]}
    if partial:
        check(listing.get(mark)==expected[mark] or listing.get(MAIN)==expected[MAIN] or listing.get(HELP)==expected[HELP],'Tidak ada identitas instalasi yang cocok.')

    for n in (MAIN,HELP,STREAMDIR+'/sl.interposer.dll'):
        if partial and n not in listing:continue
        check(listing.get(n)==expected[n],'Bukan Combo yang dikenal atau hash berubah: '+n)
    for n in expected:
        if n in listing:check(listing[n]==expected[n],'Hash berbeda: '+n)
    if STATE in listing:check((path/STATE).read_bytes().strip().lower()==b'winmm.dll','State lama berbeda')
    check(STATE in listing or mark in listing or (listing.get(MAIN)==expected[MAIN] and listing.get(HELP)==expected[HELP]),'Tidak ada penanda Combo yang dikenal')
    extras=[]
    for n in listing:
        if n.endswith('/') and n.rstrip('/') in [MAIN,HELP,STATE,mark]:raise ValueError('Folder tidak sesuai')
        if not n.endswith('/') and n not in expected and n!=STATE:
            # A legacy settings sidecar. Preserve bytes only, never load as settings.
            if n.casefold()=='mfg-unlocker/rtx40mfg-ui.ini.prehp':continue
            if not (n.startswith(CONFIG+'/') and Path(n).suffix.lower() in ('.ini','.json','.txt','.log','.bak','.csv','.xml','.cfg','.toml','.dat')):
                extras.append(n)
    check(not extras,'File ekstra perlu ditinjau: '+', '.join(sorted(extras)))
def copyset(src,dest):
    for n in names():
        p=src/n
        if not exists(p):continue
        if p.is_dir():shutil.copytree(p,dest/n,symlinks=True)
        else:shutil.copy2(p,dest/n,follow_symlinks=False)
def backup(root,store,mode,listing):
    dest=store/(datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'-'+mode)
    dest.mkdir()
    data=dest/'files';data.mkdir()
    copyset(root,data)
    check(inventory(data)==listing,'Backup tidak cocok. Game belum diubah.')
    with (dest/'manifest.json').open('x',encoding='utf8') as f:json.dump(listing,f,sort_keys=True,indent=2)
    print('Backup terverifikasi:',dest)
    return dest
def snapshot(dest):
    plain(dest);plain(dest/'files');plain(dest/'manifest.json')
    listing=inventory(dest/'files')
    check(listing==json.loads((dest/'manifest.json').read_text('utf8')),'Isi backup telah berubah')
    recognised(dest/'files',listing)
    return listing
def swap(root,stage,previous,desired,work):
    old=work/'old';old.mkdir()
    saved=[];added=[]
    check(inventory(root)==previous and inventory(stage)==desired,'File berubah sebelum pemasangan')
    closed()
    try:
        for n in reversed(names()):
            if exists(root/n):
                (root/n).rename(old/n);saved.append(n)
        for n in names():
            if exists(stage/n):
                check(not exists(root/n),'Target muncul saat transaksi')
                (stage/n).rename(root/n);added.append(n)
        check(inventory(root)==desired,'Validasi akhir gagal')
    except BaseException:
        for n in reversed(added):(root/n).rename(stage/n)
        for n in reversed(saved):(old/n).rename(root/n)
        check(inventory(root)==previous,'Periksa backup sebelum membuka game')
        raise
def manage(root,mode,files=None,ask=input):
    closed()
    for n in ('dxgi.dll','d3d11.dll','dinput8.dll','version.dll','MFGUnlocker.dll'):
        check(not exists(root/n),'Konflik: '+n)
    store=root/VAULT
    if not exists(store):store.mkdir()
    check(not list(store.glob('work-*')),'Transaksi lama belum selesai. Periksa folder TRS22-Combo-Backups.')
    listing=inventory(root)
    if listing:recognised(root,listing,partial=mode in ('upgrade','remove'))
    if mode!='restore':check(bool(listing),'Instalasi tidak ditemukan')
    source=None
    if mode=='restore':
        items=sorted([p for p in store.iterdir() if p.is_dir() and (p/'manifest.json').is_file() and (p/'manifest.json').stat().st_size>2],reverse=True)
        check(items,'Belum ada backup yang dapat dipulihkan.')
        for i,p in enumerate(items,1):print(i,p.name)
        index=int(ask('Nomor backup > '))
        check(1<=index<=len(items),'Nomor tidak valid')
        source=items[index-1]
        wanted=snapshot(source)
    if mode=='restore':
        word='PULIHKAN' if source else 'LEPAS'
        check(ask('Ketik '+word+' untuk melanjutkan > ').strip()==word,'Batal')
    progress(72,'Membuat dan memeriksa backup')
    if listing:backup(root,store,mode,listing)
    work=store/('work-'+uuid.uuid4().hex)
    stage=work/'new';stage.mkdir(parents=True)
    try:
        if source:
            copyset(source/'files',stage)
            check(inventory(stage)==wanted,'Backup tidak konsisten')
        elif mode=='upgrade':
            copyset(root,stage)
            for n,b in files.items():
                if n.startswith(CONFIG+'/') and exists(stage/n):continue
                (stage/n).parent.mkdir(exist_ok=True)
                (stage/n).write_bytes(b)
            wanted=inventory(stage)
            recognised(stage,wanted)
            check(all(wanted.get(n)==h for n,h in expected.items()),'Verifikasi paket gagal')
            check(all(wanted.get(n)==v for n,v in listing.items() if n.startswith(CONFIG+'/')),'Konfigurasi berubah')
        else:wanted={}
        progress(89,'Menerapkan perubahan terverifikasi')
        swap(root,stage,listing,wanted,work)
    except BaseException:
        if inventory(root)==listing:shutil.rmtree(work)
        else:print('Jangan buka Trainz. Periksa cadangan dan',work)
        raise
    shutil.rmtree(work)
    print({'upgrade':'REPAIR OK. Konfigurasi dipertahankan.','remove':'LEPAS OK. Cadangan tersimpan.','restore':'PULIH OK. Isi file cocok dengan backup.'}[mode])
