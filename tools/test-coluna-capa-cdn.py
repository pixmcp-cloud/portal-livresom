"""Verify CDN equivalence using installed PHP GD; no real customer data.""" 
import hashlib,subprocess,tempfile
from pathlib import Path
from importlib.util import module_from_spec,spec_from_file_location
spec=spec_from_file_location("worker",Path(__file__).with_name("publicar-fila-coluna-qa.py"))
w=module_from_spec(spec);spec.loader.exec_module(w)
with tempfile.TemporaryDirectory() as d:
 p=Path(d)
 code='''$a=imagecreatetruecolor(320,180);for($y=0;$y<180;$y++)for($x=0;$x<320;$x++)imagesetpixel($a,$x,$y,imagecolorallocate($a,$x%256,$y%256,120));imagepng($a,$argv[1]);$b=imagecreatetruecolor(300,169);imagecopyresampled($b,$a,0,0,0,0,300,169,320,180);imagepng($b,$argv[2]);$c=imagecreatetruecolor(300,169);imagepng($c,$argv[3]);'''
 subprocess.run(["php","-r",code,str(p/"a"),str(p/"b"),str(p/"c")],check=True,timeout=15)
 a,b,c=[(p/x).read_bytes() for x in ("a","b","c")]
 h=hashlib.sha256(a).hexdigest()
 assert w.photo_equivalent(a,a,h)
 assert w.photo_equivalent(a,b,h)
 assert not w.photo_equivalent(a,c,h)
 assert not w.photo_equivalent(c,b,h)
 assert not w.photo_equivalent(None,b,h)
 print("PASS: 5 checks, exact/CND resize accepted, unrelated/wrong-reference rejected")
