// Life at the airport: jets fly over, the crew is at work, and the desks answer.
let next=3,flights=0,flying=false,pass=false,guest=8,guests=0
Loaded.on("start",()=>{
  Loaded.say("Welcome to Skyline Airport. Check in at a desk, then find gate A1.")
  Loaded.add("clerk1","lioness",{x:11,y:24,dir:4,pose:"stand"})
  Loaded.add("clerk2","rook",{x:14,y:24,dir:4,pose:"stand"})
  Loaded.add("guard","sola",{x:20,y:21,z:1,dir:4,pose:"wave"})
  Loaded.add("tourist","cub",{x:29,y:29,dir:2,pose:"stand"})
})
function fly(){
  if(flying)return
  flying=true;flights++
  const y=flights%2?6:9
  Loaded.add("jet","jet",flights%2?{x:-6,y,z:7,rot:2,shadow:false}:{x:46,y:14,z:9,rot:6,shadow:false})
  Loaded.move("jet",flights%2?{x:48,y,z:10}:{x:-8,y:14,z:10},11,"line")
  Loaded.sound("whoosh",.6,.4)
}
const stroll=[[29,29],[33,29],[33,23],[29,23]]
Loaded.on("arrived",({id})=>{if(id==="jet"){Loaded.remove("jet");flying=false;next=16}})
Loaded.on("tick",({dt})=>{
  if(!flying&&(next-=dt)<0)fly()
  if((guest-=dt)<0){guest=9;guests=(guests+1)%4;const[x,y]=stroll[guests];Loaded.move("tourist",{x,y},4)}
})
Loaded.on("interact",({object})=>{
  const m=object.model
  if(m==="desk"){pass=true;Loaded.sound("coin");Loaded.say("Here is your boarding pass: Coral Bay, gate A1. Have a lovely flight!")}
  else if(m==="scanner"){Loaded.sound("tick");Loaded.say(pass?"All clear. The gates are up the stairs.":"Please get your boarding pass at the check-in desk first.")}
  else if(m==="carousel"){Loaded.sound("roll");Loaded.say("Round and round. Yours is always the last one.")}
  else if(m==="taxi"){Loaded.sound("tap");Loaded.say("Downtown? Hop in, the city never sleeps.")}
  else if(m==="globe"){Loaded.sound("splash");Loaded.say("You throw in a coin and wish for a window seat.")}
  else if(m==="trolley"){Loaded.sound("slide");Loaded.say("One wheel squeaks. Of course it does.")}
})
Loaded.on("enter",({x,y})=>{
  if(pass&&y<=21&&x>=17&&x<=20){pass=false;Loaded.sound("win");Loaded.say("Flight to Coral Bay is boarding. Look up!");fly()}
})
