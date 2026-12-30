(()=>{
 const root=document.documentElement;
 if(window.self!==window.top){root.classList.add('embedded');return}
 const classroom=!!document.querySelector('#steps');
 root.classList.add(classroom?'classroom':'standalone');
 const bar=document.createElement('div');
 bar.className='skybar';
 bar.innerHTML='<a href="../dersler.html" aria-label="Türk Lisanı · Tüm dersler"><img src="../assets/turk-lisani.webp" alt="Türk Lisanı"></a><a href="../dersler.html#dersler">Dersler</a><a href="index.html">Renkler</a><a href="sozcuk-avi.html">Sözcük Avı</a><a href="materyaller.html">Materyaller</a>';
 for(const a of bar.querySelectorAll('a'))if(a.pathname===location.pathname)a.setAttribute('aria-current','page');
 document.body.prepend(bar);
 if(classroom){
 const h=document.querySelector('body>header');
 h.insertAdjacentHTML('afterbegin','<img class="sky-ela" alt="" src="../assets/ela.webp">');
 h.insertAdjacentHTML('beforeend','<img class="sky-mavi" alt="" src="../assets/mavi.webp">');
 }
})();
