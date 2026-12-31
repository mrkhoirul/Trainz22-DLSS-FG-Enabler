import runpy,shutil,tempfile,sys
from pathlib import Path
p=Path(sys.argv[1])
a=runpy.run_path(str(p/'Trainz.py'))
g=a['apply'].__globals__
def block(fn):
 try:fn()
 except ValueError as ex:print("blocked",ex);return
 raise AssertionError
with tempfile.TemporaryDirectory() as d:
 k=Path(d);r=k/'Steam & Games';r.mkdir();(r/'TRS22.exe').write_bytes(b'untouched')
 for n in ('manage.py','TRS22Owner.dll'):shutil.copy(p/n,k)
 shutil.copy(sys.argv[2],k/a['ZIP'])
 g['HERE']=k;g['closed']=lambda:None
 def app(mode):a['apply'](r,mode,lambda q:'143832')
 app('install')
 block(lambda:app('install'))
 import os
 if os.environ.get('OLD_DLL'):
  shutil.copy(os.environ['OLD_DLL'],r/'TRS22Owner.dll')
  app('repair')
  a['inspect'](r)
  print('PASS previous helper repair')
 cfg=r/a['CFG'];cfg.write_bytes(b'test config')
 hp=r/'MFG-Unlocker/RTX40MFG-UI.ini.preHP';hp.write_bytes(b'abc')
 (r/'WINMM.dll').unlink()
 app('repair')
 assert cfg.read_bytes()==b'test config' and hp.read_bytes()==b'abc'
 assert a['sha']((r/'WINMM.dll').read_bytes())==a['COMBO']
 (r/'TRS22Owner.dll').write_bytes(b'unknown')
 block(lambda:app('repair'));block(lambda:app('remove'))
 assert (r/'TRS22Owner.dll').read_bytes()==b'unknown'
 (r/'TRS22Owner.dll').unlink()
 app('repair')
 a['inspect'](r)
 (r/a['MARK']).unlink();(r/'TRS22-MFG-143832.state').write_text('winmm.dll')
 app('repair');a['inspect'](r)
 app('remove')
 assert not cfg.exists() and not (r/'WINMM.dll').exists()
 assert (r/'TRS22.exe').read_bytes()==b'untouched'
 assert len(list((r/'TRS22-Combo-Backups').glob('*/files/MFG-Unlocker/RTX40MFG-UI.ini.preHP')))==4
 app('install')
 print('PASS install, missing DLL repair, conflict protection, legacy, backup, remove, reinstall')
