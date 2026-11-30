const assert=require('node:assert/strict'),nfts=require('./wallet-nfts.js');
class Element {
    constructor(tag){this.tag=tag;this.children=[];}
    append(...children){this.children.push(...children);}
}
const doc={createElement:tag=>new Element(tag)},wallet='0x'+'a'.repeat(40);
const index={[wallet]:[
    {id:78,name:'<script>example</script>',current:true,checked_at:'2026-11-30'},
    {id:313,name:'Other',current:false},
    {id:3871,name:'Third',current:false}
]};
assert.equal(nfts.records(wallet.toUpperCase(),index).length,3);
assert.deepEqual(nfts.records('0x'+'b'.repeat(40),index),[]);
const container=new Element('td');nfts.render(container,wallet,index,doc);
const box=container.children[0];
assert.equal(box.children[0].children[0].textContent,'Snapshot owner');
assert.equal(box.children[0].children[1].textContent,'<script>example</script> (78)');
assert.equal(box.children[0].children[1].href,'index.html?nft=78');
assert.equal(box.children[1].children[0].textContent,'History record');
assert.equal(box.children[2].tag,'details');
assert.equal(box.children[2].children[0].textContent,'Show 1 more NFTs');
assert.equal(box.children[2].children[1].children[1].textContent,'Third (3871)');
assert.equal(box.children[3].href,'graph.html?root='+wallet);
const unknown=new Element('td');nfts.render(unknown,'unknown',index,doc);
assert.equal(unknown.children[0].children[0].textContent,'No NFT link in database');
console.log('Wallet NFT checks passed: current/history labels, literal names, character and graph links, expandable lists and unknown wallets.');
