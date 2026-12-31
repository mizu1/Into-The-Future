'use strict';
// Local, single-player ITF companion for the one 1.15.3 build checked by the launcher.
// Fixed point amounts throughout, 100000 units to the pound. No permanent patch.
const game=Process.mainModule;
if(game.name.toLowerCase()!=='victoria3.exe'||Process.arch!=='x64')throw Error('unsupported game');
const slots=Memory.alloc(65537*24*8);
const choices=Memory.alloc(100);
const catalog=Object.entries(/*GAME_GOODS*/null);
if(catalog.length!==35||new Set(catalog.map(pair=>pair[1])).size!==35||
   catalog.some(pair=>!Number.isInteger(pair[1])||pair[1]<0||pair[1]>=100))
    throw Error('invalid goods catalog');
const calc=new CModule(`
#include <gum/guminterceptor.h>
extern gint64 slots[];
extern guint8 choices[];
static gint64 *target(guint64 pop) {
    if(!pop) return 0;
    guint8 *p=(guint8*)pop;
    if(*(gint32*)(p+80)>slots[1])return 0;
    guint32 id=*(guint32*)(p+8);
    for(guint32 i=0;i<64;i++){
        gint64 *r=slots+24*(1+((id+i)&65535));
        if(!r[0])return 0;
        if(r[0]!=(gint64)pop)continue;
        if(id!=r[1] || *(guint32*)(p+64)!=r[2] || *(guint32*)(p+68)!=r[3])return 0;
        return r;
    }
    return 0;
}
static gint64 min64(gint64 x, gint64 y){return x<y?x:y;}
static gint64 cost(gint64 x, gint64 price){return x*price/100000;}
static gint64 total(gint64 x,gint64 scale,gint64 price){return cost(cost(x,scale),price);}
static int food(int k){return k==7||k==8||k==11||k==38||k==39;}
static int eligible(int k){return k>=0 && k<100 && choices[k];}
void price_basket(GumInvocationContext *ic){
    if(!slots[0])return;
    GumCpuContext *cpu=ic->cpu_context;
    guint8 *sp=(guint8*)cpu->rsp;
    gint64 ra=*(gint64*)(sp+0x918)-slots[5];
    if(ra!=0xe73498 && ra!=0xe73579 && ra!=0xe73a3e)return;
    gint64 *r=target(*(guint64*)(sp+0x930));
    if(!r)return;
    int actual=ra!=0xe73579;
    if(ra==0xe73498)r[8]++;
    if(r[8]!=1)return;
    guint8 *vec=sp+0x30;
    int n=*(int*)(vec+12);
    gint64 scale=cpu->rbx;
    if(n<1||n>96||scale<1||scale>3000000)return;
    guint8 *rows=*(guint8**)vec;
    gint64 *prices=*(gint64**)((guint8*)cpu->rdi+0x9d8);
    gint64 gross=0,base=0,net=0,fcut=0;
    for(int i=0;i<n;i++){
        guint8 *row=rows+i*40;
        int k=*(guint32*)(*(guint8**)row+16);
        gint64 q=*(gint64*)(row+8);
        if(k<0||k>=100||q<0||q>6000000||prices[k]<0||prices[k]>60000000)return;
        gint64 due=total(q,scale,prices[k]);
        gross+=due;
        if(eligible(k))base+=due;
    }
    // Compute one rate across all qualifying lines. Apply the same means test to
    // the hypothetical next wealth rung, never post it as a second receipt.
    gint64 need=gross-r[7];
    gint64 allow=need>0?min64(min64(need,r[4]),base):0;
    gint64 rate=base>0?(gint64)(((double)allow/base)*1000000.0):0;
    gint64 room=allow;
    for(int i=0;i<n;i++){
        guint8 *row=rows+i*40;
        int k=*(guint32*)(*(guint8**)row+16);
        gint64 *q=(gint64*)(row+8);
        gint64 old=*q,quote=prices[k],before=total(old,scale,quote);
        if(rate && eligible(k) && before>0){
            gint64 cut=old*rate/1000000;
            if(before-total(old-cut,scale,quote)>room){
                gint64 lo=0,hi=cut;
                while(lo<hi){
                    gint64 mid=(lo+hi+1)/2;
                    if(before-total(old-mid,scale,quote)>room)hi=mid-1;
                    else lo=mid;
                }
                cut=lo;
            }
            *q=old-cut;
            room-=before-total(*q,scale,quote);
            if(food(k))fcut+=cost(old,quote)-cost(*q,quote);
        }
        net+=total(*q,scale,quote);

    }
    if(actual){
        r[9]=n;r[10]=scale;r[11]=ra==0xe73a3e;r[12]=base;r[13]=gross;r[14]=net;
        r[15]=gross-net;r[16]=fcut;r[17]=rate;r[18]=need;
    }
}
void food_cost(GumInvocationContext *ic){
    if(!slots[0])return;
    GumCpuContext *cpu=ic->cpu_context;
    gint64 *r=target(cpu->r14);
    if(!r)return;
    gint64 *v=(gint64*)cpu->rax;
    r[19]++;r[20]=*v;
    if(r[16]>0 && *v>0)*v-=min64(r[16],*v);
    r[21]=*v;
}
`,{slots,choices});
const keep=[];
function trace(address,callback){keep.push(Interceptor.attach(game.base.add(address),callback))}
const slot=j=>slots.add(j*24*8);
const number=(p,i)=>p.add(8*i).readS64().toNumber();
const set=(p,i,x)=>p.add(8*i).writeS64(x);
slots.add(40).writePointer(game.base);
trace(0xdacbc1,calc.price_basket);
trace(0xbd19a6,calc.food_cost);
let previous=[],frame=null,held=0,country=null,serial=0,failed=false;
const markers=new Map();
function suspend(reason){
    slots.writeS64(0);
    frame=null;failed=true;
    send({fault:reason});
}
function collect(){
    slots.writeS64(0);
    const history=new Map();
    let amount=0,unemployed=0,beneficiaries=0,gross=0,self=0;
    for(const entry of previous){
        const p=slot(entry.slot),saved=number(p,15),before=number(p,13),net=number(p,14);
        if(saved<0||before-net!==saved||saved>number(p,4)||saved>number(p,12))throw Error('invalid receipt');
        if(saved>0)beneficiaries++;
        if(entry.unemployed)unemployed+=saved;
        gross+=before;self+=net;amount+=saved;
        history.set(entry.id,{saved,net});
        p.writeS64(0);
    }
    previous=[];
    if(!Number.isSafeInteger(amount)||amount>held)throw Error('unfunded');
    return {amount,unemployed,beneficiaries,gross,self,history};
}
function population(p){
    const f=frame,log=f.reading;
    f.reading=null;
    if(!log||!Number.isSafeInteger(log.income)||!Number.isSafeInteger(log.expenses))return;
    const id=p.add(8).readU32(),state=p.add(64).readU32(),job=p.add(68).readU32();
    const wealth=p.add(80).readS32();
    if(!f.goods.length||wealth>f.cap||wealth<0||f.seen.has(id)||log.income<0||log.expenses<0)return;
    f.seen.add(id);
    const last=f.history.get(id);
    const other=last?Math.max(0,log.expenses-last.net):0;
    const available=Math.max(0,log.income-other);
    const target=Math.floor(available*(wealth<f.cap?0.80:0.99));
    const want=Math.max(0,log.expenses+(last?last.saved:0)-log.income+available-target);
    if(!want||!Number.isSafeInteger(want))return;
    const unemployed=job===4294967295;
    f.rows.push({id,p,state,job,unemployed,wealth,target,want,next:0,weight:want*(unemployed?1.25:1)*(f.cap+1-wealth)});
}
function allocate(f,balance,account){
    frame=null;
    const pool=f.open-balance;
    if(!Number.isSafeInteger(pool)||pool<0||pool>Math.max(0,Math.floor(f.open/50))+2)throw Error('invalid budget');
    let room=pool;
    for(let i=0;room>0&&i<32;i++){
        const waiting=f.rows.filter(r=>r.next<r.want);
        const total=waiting.reduce((s,r)=>s+r.weight,0);
        if(!total)break;
        const begin=room;
        for(const r of waiting){
            const add=Math.min(room,r.want-r.next,Math.floor(begin*(r.weight/total)));
            r.next+=add;room-=add;
        }
        if(room===begin)break;
    }
    let assigned=0,skipped=0;
    for(const r of f.rows){
        if(!r.next)continue;
        let j=0;
        for(let offset=0;offset<64;offset++){
            const index=1+((r.id+offset)&65535);
            if(slot(index).readPointer().isNull()){j=index;break}
        }
        if(!j){skipped++;continue}
        const p=slot(j);
        p.writePointer(r.p);
        const fields=[r.id,r.state,r.job,r.next,0,0,r.target];
        for(let i=1;i<22;i++)set(p,i,fields[i-1]||0);
        previous.push({id:r.id,slot:j,unemployed:r.unemployed});
        assigned+=r.next;
    }
    if(assigned>pool)throw Error('allocation');
    // Release headroom that no household needs before returning to the journal.
    if(pool>assigned)account.writeS64(f.open-assigned);
    set(slots,1,f.cap);
    choices.writeByteArray(f.flags);
    send({round:++serial,cap:f.cap,goods:f.goods,held,paid:f.amount,unemployed:f.unemployed,beneficiaries:f.beneficiaries,gross:f.gross,self:f.self,pool,assigned,skipped,groups:previous.length});
    held=assigned;
    slots.writeS64(previous.length);
}
// Only consider the three adjacent data bindings within an acknowledged cycle.
trace(0x20757c0,{onLeave(p){if(frame&&frame.tid===this.threadId)frame.reading={expenses:number(p,0)}}});
trace(0x2075780,{onLeave(p){if(frame&&frame.tid===this.threadId&&frame.reading)frame.reading.income=number(p,0)}});
trace(0x2075fe2,function(){
    if(frame&&frame.tid===this.threadId)try{population(this.context.rax)}catch(e){suspend(String(e))}
});
trace(0x1dbbae2,function(){
    if(failed)return;
    try{
        const tid=this.threadId,c=this.context.rax,account=c.add(0x1330);
        const cash=number(account,0);
        if(!Number.isSafeInteger(cash))return;
        if(frame&&frame.tid===tid){
            if(!c.equals(country))throw Error('country changed mid-round');
            // Independent fixed-point offsets are immediately reversed by game script.
            if(frame.words.length<3){
                const word=cash-frame.open-10000;
                if(!Number.isSafeInteger(word)||word<0||word>=[262144,131072,100][frame.words.length])
                    throw Error('invalid ration settings');
                frame.words.push(word);
                if(frame.words.length===3){
                    frame.cap=word;
                    if(!word)throw Error('missing wealth limit');
                    frame.flags=new Array(100).fill(0);
                    frame.goods=[];
                    catalog.forEach(([name,id],i)=>{
                        if(frame.words[Math.floor(i/18)] & (1<<(i%18))){
                            frame.flags[id]=1;
                            frame.goods.push(name);
                        }
                    });
                }
                return;
            }
            allocate(frame,cash,account);
            return;
        }
        const m=markers.get(tid);
        const delta=m&&c.equals(m.c)?cash-m.cash:0;
        markers.set(tid,{cash,c,armed:delta===12341});
        if(!m||!m.armed||![2376,2379].includes(delta))return;
        markers.delete(tid);
        if(frame||(country&&!country.equals(c)&&held))throw Error('one active treasury per session');
        country=c;
        const result=collect();
        const open=cash-12341-delta-result.amount;
        if(!Number.isSafeInteger(open))throw Error('invalid reserves');
        account.writeS64(open);
        if(delta===2379){
            send({closed:true,held,paid:result.amount,refund:held-result.amount});
            country=null;held=0;
        }else{
            frame=Object.assign(result,{tid,open,words:[],seen:new Set(),rows:[],reading:null});
        }
    }catch(e){suspend(String(e))}
});
send({ready:keep.length});

