/* Build the standalone comparison with local, unaltered user screenshots.
   The four images are embedded only in the viewer, never in the game. */
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'..'),output=path.join(root,'compare.html');
const get=file=>fs.readFileSync(file,'utf8');
const encode=(file,mime)=>'data:image/'+mime+';base64,'+fs.readFileSync(file).toString('base64');
const template=get(path.join(__dirname,'compare.html.in'));
const args=process.argv.slice(2);
let photo,old;
if(args.length===2){
  [photo,old]=args.map(f=>encode(f,'png'));
}else{
  assert(!args.length&&fs.existsSync(output),'Supply both original PNG screenshots for the first build');
  const item=get(output).split('id="shots">')[1].split('</script>')[0];
  ({photo,old}=JSON.parse(item));
}
const studio=encode(path.join(root,'previews/wing-studio.jpg'),'jpeg');
const circuit=encode(path.join(root,'previews/wing-track.jpg'),'jpeg');
const document=template.replace('<!-- RB20:compare -->',JSON.stringify({photo,old,studio,circuit}));
assert(document.includes('data:image/png;')&&document.includes('data:image/jpeg;'));
fs.writeFileSync(output,document);
console.log(output,Buffer.byteLength(document));
