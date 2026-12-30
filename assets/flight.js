(async()=>{
 const nest=document.querySelector('.nest'), motion=matchMedia('(prefers-reduced-motion: reduce)');
 if(!nest||motion.matches||!nest.animate)return;
 const sprite=new Image();sprite.src='assets/kanat.webp';
 try{await Promise.all([sprite,...document.querySelectorAll('.brand img')].map(img=>img.decode()))}catch{return}
 if(scrollY>30||motion.matches)return;
 const r=nest.getBoundingClientRect(),cards=document.querySelector('.lessons').getBoundingClientRect();
 const x=cards.left-r.left,y=Math.min(cards.top+20,innerHeight-r.height)-r.top;
 if(y<60)return;
 const points=[[1,1,.75],[.79,.78,.85],[.55,1,.9],[.3,.82,.9],[.12,.52,.85],[0,0,1]];
 nest.classList.add('flying');
 const flight=nest.animate(points.map(([a,b,k])=>({transform:'translate('+x*a+'px,'+y*b+'px) scale('+k+')'})),{duration:3700,easing:'ease-in-out'});
 const stop=()=>flight.cancel();
 for(const event of ['scroll','resize'])window.addEventListener(event,stop,{once:true});
 try{await flight.finished}catch{}finally{nest.classList.remove('flying');for(const event of ['scroll','resize'])window.removeEventListener(event,stop)}
})();
