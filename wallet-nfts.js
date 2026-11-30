(function(root,factory){if(typeof module==='object'&&module.exports)module.exports=factory();else root.WalletNfts=factory();})(typeof globalThis==='object'?globalThis:this,()=>{
    'use strict';
    function records(wallet,index){
        return Object.hasOwn(index,String(wallet).toLowerCase())?index[String(wallet).toLowerCase()]:[];
    }
    function render(container,wallet,index,doc=document){
        const rows=records(wallet,index),box=doc.createElement('div');box.className='wallet-nfts';
        function show(parent,row){
            const line=doc.createElement('div'),badge=doc.createElement('span'),link=doc.createElement('a');
            badge.className=row.current?'nft-current':'nft-history';badge.textContent=row.current?'Snapshot owner':'History record';
            if(row.current&&row.checked_at)badge.title='Ownership checked '+row.checked_at;
            link.href='index.html?nft='+row.id;link.textContent=row.name+' ('+row.id+')';
            line.append(badge,link);parent.append(line);
        }
        rows.slice(0,2).forEach(row=>show(box,row));
        if(rows.length>2){
            const details=doc.createElement('details'),summary=doc.createElement('summary');summary.textContent='Show '+(rows.length-2)+' more NFTs';details.append(summary);
            rows.slice(2).forEach(row=>show(details,row));box.append(details);
        }
        if(!rows.length){const empty=doc.createElement('span');empty.textContent='No NFT link in database';box.append(empty);}
        if(rows.length){const graph=doc.createElement('a');graph.className='wallet-nft-graph';graph.href='graph.html?root='+encodeURIComponent(wallet.toLowerCase());graph.textContent='Explore ownership →';box.append(graph);}
        container.append(box);
    }
    return {records,render};
});
