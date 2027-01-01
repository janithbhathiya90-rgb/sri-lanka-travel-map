/* Things to do: outlines the current month, and lets the hub show what is in season in a chosen month. */
(function(){
  var now=new Date().getMonth()+1;
  document.querySelectorAll('.mbar [data-m="'+now+'"]').forEach(function(x){x.classList.add("cur")});
  document.addEventListener("click",function(ev){
    var a=ev.target.closest&&ev.target.closest("a[data-tour]");
    if(a&&window.dataLayer)dataLayer.push({event:"tour_click",tour:a.dataset.tour,page:location.pathname});
  });
  var sel=document.getElementById("xm");if(!sel)return;
  var cards=[].slice.call(document.querySelectorAll("#acards .acard"));
  cards.forEach(function(c,i){c._i=i;c._w=c.querySelector(".when").textContent;c._s=JSON.parse(c.dataset.spots)});
  function draw(track){
    var m=+sel.value,n=0;
    cards.forEach(function(c){
      var w=c.querySelector(".when"),L=m?c._s.filter(function(s){return s[1].indexOf(m)>-1}):[];
      c._on=!m||L.length>0;if(c._on)n++;
      c.classList.toggle("off",!c._on);
      w.textContent=!m?c._w:L.length?"Go to "+L.slice(0,3).map(function(s){return s[0]}).join(", ")+(L.length>3?" and more":""):"Not in season";
    });
    cards.slice().sort(function(a,b){return (b._on-a._on)||(a._i-b._i)}).forEach(function(c){c.parentNode.appendChild(c)});
    document.getElementById("xms").textContent=m?n+" of "+cards.length+" are in season":"";
    if(track&&window.dataLayer)dataLayer.push({event:"experience_month",month:m});
  }
  sel.addEventListener("change",function(){draw(true)});
  draw(false);
})();
