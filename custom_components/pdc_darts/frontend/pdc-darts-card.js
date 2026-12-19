/**
 * @license
 * Copyright 2019 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */var k=globalThis,H=k.ShadowRoot&&(k.ShadyCSS===void 0||k.ShadyCSS.nativeShadow)&&"adoptedStyleSheets"in Document.prototype&&"replace"in CSSStyleSheet.prototype,z=Symbol(),st=new WeakMap,E=class{constructor(t,e,s){if(this._$cssResult$=!0,s!==z)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=t,this.t=e}get styleSheet(){let t=this.o,e=this.t;if(H&&t===void 0){let s=e!==void 0&&e.length===1;s&&(t=st.get(e)),t===void 0&&((this.o=t=new CSSStyleSheet).replaceSync(this.cssText),s&&st.set(e,t))}return t}toString(){return this.cssText}},it=n=>new E(typeof n=="string"?n:n+"",void 0,z),I=(n,...t)=>{let e=n.length===1?n[0]:t.reduce((s,i,r)=>s+(a=>{if(a._$cssResult$===!0)return a.cssText;if(typeof a=="number")return a;throw Error("Value passed to 'css' function must be a 'css' function result: "+a+". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.")})(i)+n[r+1],n[0]);return new E(e,n,z)},nt=(n,t)=>{if(H)n.adoptedStyleSheets=t.map(e=>e instanceof CSSStyleSheet?e:e.styleSheet);else for(let e of t){let s=document.createElement("style"),i=k.litNonce;i!==void 0&&s.setAttribute("nonce",i),s.textContent=e.cssText,n.appendChild(s)}},j=H?n=>n:n=>n instanceof CSSStyleSheet?(t=>{let e="";for(let s of t.cssRules)e+=s.cssText;return it(e)})(n):n;/**
 * @license
 * Copyright 2017 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */var{is:bt,defineProperty:xt,getOwnPropertyDescriptor:At,getOwnPropertyNames:St,getOwnPropertySymbols:Et,getPrototypeOf:Ct}=Object,O=globalThis,rt=O.trustedTypes,Pt=rt?rt.emptyScript:"",Rt=O.reactiveElementPolyfillSupport,C=(n,t)=>n,B={toAttribute(n,t){switch(t){case Boolean:n=n?Pt:null;break;case Object:case Array:n=n==null?n:JSON.stringify(n)}return n},fromAttribute(n,t){let e=n;switch(t){case Boolean:e=n!==null;break;case Number:e=n===null?null:Number(n);break;case Object:case Array:try{e=JSON.parse(n)}catch{e=null}}return e}},ot=(n,t)=>!bt(n,t),at={attribute:!0,type:String,converter:B,reflect:!1,useDefault:!1,hasChanged:ot};Symbol.metadata??=Symbol("metadata"),O.litPropertyMetadata??=new WeakMap;var f=class extends HTMLElement{static addInitializer(t){this._$Ei(),(this.l??=[]).push(t)}static get observedAttributes(){return this.finalize(),this._$Eh&&[...this._$Eh.keys()]}static createProperty(t,e=at){if(e.state&&(e.attribute=!1),this._$Ei(),this.prototype.hasOwnProperty(t)&&((e=Object.create(e)).wrapped=!0),this.elementProperties.set(t,e),!e.noAccessor){let s=Symbol(),i=this.getPropertyDescriptor(t,s,e);i!==void 0&&xt(this.prototype,t,i)}}static getPropertyDescriptor(t,e,s){let{get:i,set:r}=At(this.prototype,t)??{get(){return this[e]},set(a){this[e]=a}};return{get:i,set(a){let h=i?.call(this);r?.call(this,a),this.requestUpdate(t,h,s)},configurable:!0,enumerable:!0}}static getPropertyOptions(t){return this.elementProperties.get(t)??at}static _$Ei(){if(this.hasOwnProperty(C("elementProperties")))return;let t=Ct(this);t.finalize(),t.l!==void 0&&(this.l=[...t.l]),this.elementProperties=new Map(t.elementProperties)}static finalize(){if(this.hasOwnProperty(C("finalized")))return;if(this.finalized=!0,this._$Ei(),this.hasOwnProperty(C("properties"))){let e=this.properties,s=[...St(e),...Et(e)];for(let i of s)this.createProperty(i,e[i])}let t=this[Symbol.metadata];if(t!==null){let e=litPropertyMetadata.get(t);if(e!==void 0)for(let[s,i]of e)this.elementProperties.set(s,i)}this._$Eh=new Map;for(let[e,s]of this.elementProperties){let i=this._$Eu(e,s);i!==void 0&&this._$Eh.set(i,e)}this.elementStyles=this.finalizeStyles(this.styles)}static finalizeStyles(t){let e=[];if(Array.isArray(t)){let s=new Set(t.flat(1/0).reverse());for(let i of s)e.unshift(j(i))}else t!==void 0&&e.push(j(t));return e}static _$Eu(t,e){let s=e.attribute;return s===!1?void 0:typeof s=="string"?s:typeof t=="string"?t.toLowerCase():void 0}constructor(){super(),this._$Ep=void 0,this.isUpdatePending=!1,this.hasUpdated=!1,this._$Em=null,this._$Ev()}_$Ev(){this._$ES=new Promise(t=>this.enableUpdating=t),this._$AL=new Map,this._$E_(),this.requestUpdate(),this.constructor.l?.forEach(t=>t(this))}addController(t){(this._$EO??=new Set).add(t),this.renderRoot!==void 0&&this.isConnected&&t.hostConnected?.()}removeController(t){this._$EO?.delete(t)}_$E_(){let t=new Map,e=this.constructor.elementProperties;for(let s of e.keys())this.hasOwnProperty(s)&&(t.set(s,this[s]),delete this[s]);t.size>0&&(this._$Ep=t)}createRenderRoot(){let t=this.shadowRoot??this.attachShadow(this.constructor.shadowRootOptions);return nt(t,this.constructor.elementStyles),t}connectedCallback(){this.renderRoot??=this.createRenderRoot(),this.enableUpdating(!0),this._$EO?.forEach(t=>t.hostConnected?.())}enableUpdating(t){}disconnectedCallback(){this._$EO?.forEach(t=>t.hostDisconnected?.())}attributeChangedCallback(t,e,s){this._$AK(t,s)}_$ET(t,e){let s=this.constructor.elementProperties.get(t),i=this.constructor._$Eu(t,s);if(i!==void 0&&s.reflect===!0){let r=(s.converter?.toAttribute!==void 0?s.converter:B).toAttribute(e,s.type);this._$Em=t,r==null?this.removeAttribute(i):this.setAttribute(i,r),this._$Em=null}}_$AK(t,e){let s=this.constructor,i=s._$Eh.get(t);if(i!==void 0&&this._$Em!==i){let r=s.getPropertyOptions(i),a=typeof r.converter=="function"?{fromAttribute:r.converter}:r.converter?.fromAttribute!==void 0?r.converter:B;this._$Em=i;let h=a.fromAttribute(e,r.type);this[i]=h??this._$Ej?.get(i)??h,this._$Em=null}}requestUpdate(t,e,s,i=!1,r){if(t!==void 0){let a=this.constructor;if(i===!1&&(r=this[t]),s??=a.getPropertyOptions(t),!((s.hasChanged??ot)(r,e)||s.useDefault&&s.reflect&&r===this._$Ej?.get(t)&&!this.hasAttribute(a._$Eu(t,s))))return;this.C(t,e,s)}this.isUpdatePending===!1&&(this._$ES=this._$EP())}C(t,e,{useDefault:s,reflect:i,wrapped:r},a){s&&!(this._$Ej??=new Map).has(t)&&(this._$Ej.set(t,a??e??this[t]),r!==!0||a!==void 0)||(this._$AL.has(t)||(this.hasUpdated||s||(e=void 0),this._$AL.set(t,e)),i===!0&&this._$Em!==t&&(this._$Eq??=new Set).add(t))}async _$EP(){this.isUpdatePending=!0;try{await this._$ES}catch(e){Promise.reject(e)}let t=this.scheduleUpdate();return t!=null&&await t,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){if(!this.isUpdatePending)return;if(!this.hasUpdated){if(this.renderRoot??=this.createRenderRoot(),this._$Ep){for(let[i,r]of this._$Ep)this[i]=r;this._$Ep=void 0}let s=this.constructor.elementProperties;if(s.size>0)for(let[i,r]of s){let{wrapped:a}=r,h=this[i];a!==!0||this._$AL.has(i)||h===void 0||this.C(i,void 0,r,h)}}let t=!1,e=this._$AL;try{t=this.shouldUpdate(e),t?(this.willUpdate(e),this._$EO?.forEach(s=>s.hostUpdate?.()),this.update(e)):this._$EM()}catch(s){throw t=!1,this._$EM(),s}t&&this._$AE(e)}willUpdate(t){}_$AE(t){this._$EO?.forEach(e=>e.hostUpdated?.()),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(t)),this.updated(t)}_$EM(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$ES}shouldUpdate(t){return!0}update(t){this._$Eq&&=this._$Eq.forEach(e=>this._$ET(e,this[e])),this._$EM()}updated(t){}firstUpdated(t){}};f.elementStyles=[],f.shadowRootOptions={mode:"open"},f[C("elementProperties")]=new Map,f[C("finalized")]=new Map,Rt?.({ReactiveElement:f}),(O.reactiveElementVersions??=[]).push("2.1.2");/**
 * @license
 * Copyright 2017 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */var J=globalThis,lt=n=>n,D=J.trustedTypes,ct=D?D.createPolicy("lit-html",{createHTML:n=>n}):void 0,_t="$lit$",$=`lit$${Math.random().toFixed(9).slice(2)}$`,ft="?"+$,Tt=`<${ft}>`,b=document,R=()=>b.createComment(""),T=n=>n===null||typeof n!="object"&&typeof n!="function",Z=Array.isArray,Mt=n=>Z(n)||typeof n?.[Symbol.iterator]=="function",V=`[ 	
\f\r]`,P=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,ht=/-->/g,dt=/>/g,y=RegExp(`>|${V}(?:([^\\s"'>=/]+)(${V}*=${V}*(?:[^ 	
\f\r"'\`<>=]|("|')|))|$)`,"g"),pt=/'/g,ut=/"/g,gt=/^(?:script|style|textarea|title)$/i,Q=n=>(t,...e)=>({_$litType$:n,strings:t,values:e}),o=Q(1),Bt=Q(2),Vt=Q(3),x=Symbol.for("lit-noChange"),l=Symbol.for("lit-nothing"),mt=new WeakMap,w=b.createTreeWalker(b,129);function $t(n,t){if(!Z(n)||!n.hasOwnProperty("raw"))throw Error("invalid template strings array");return ct!==void 0?ct.createHTML(t):t}var Lt=(n,t)=>{let e=n.length-1,s=[],i,r=t===2?"<svg>":t===3?"<math>":"",a=P;for(let h=0;h<e;h++){let c=n[h],p,u,d=-1,_=0;for(;_<c.length&&(a.lastIndex=_,u=a.exec(c),u!==null);)_=a.lastIndex,a===P?u[1]==="!--"?a=ht:u[1]!==void 0?a=dt:u[2]!==void 0?(gt.test(u[2])&&(i=RegExp("</"+u[2],"g")),a=y):u[3]!==void 0&&(a=y):a===y?u[0]===">"?(a=i??P,d=-1):u[1]===void 0?d=-2:(d=a.lastIndex-u[2].length,p=u[1],a=u[3]===void 0?y:u[3]==='"'?ut:pt):a===ut||a===pt?a=y:a===ht||a===dt?a=P:(a=y,i=void 0);let g=a===y&&n[h+1].startsWith("/>")?" ":"";r+=a===P?c+Tt:d>=0?(s.push(p),c.slice(0,d)+_t+c.slice(d)+$+g):c+$+(d===-2?h:g)}return[$t(n,r+(n[e]||"<?>")+(t===2?"</svg>":t===3?"</math>":"")),s]},M=class n{constructor({strings:t,_$litType$:e},s){let i;this.parts=[];let r=0,a=0,h=t.length-1,c=this.parts,[p,u]=Lt(t,e);if(this.el=n.createElement(p,s),w.currentNode=this.el.content,e===2||e===3){let d=this.el.content.firstChild;d.replaceWith(...d.childNodes)}for(;(i=w.nextNode())!==null&&c.length<h;){if(i.nodeType===1){if(i.hasAttributes())for(let d of i.getAttributeNames())if(d.endsWith(_t)){let _=u[a++],g=i.getAttribute(d).split($),N=/([.?@])?(.*)/.exec(_);c.push({type:1,index:r,name:N[2],strings:g,ctor:N[1]==="."?W:N[1]==="?"?K:N[1]==="@"?F:S}),i.removeAttribute(d)}else d.startsWith($)&&(c.push({type:6,index:r}),i.removeAttribute(d));if(gt.test(i.tagName)){let d=i.textContent.split($),_=d.length-1;if(_>0){i.textContent=D?D.emptyScript:"";for(let g=0;g<_;g++)i.append(d[g],R()),w.nextNode(),c.push({type:2,index:++r});i.append(d[_],R())}}}else if(i.nodeType===8)if(i.data===ft)c.push({type:2,index:r});else{let d=-1;for(;(d=i.data.indexOf($,d+1))!==-1;)c.push({type:7,index:r}),d+=$.length-1}r++}}static createElement(t,e){let s=b.createElement("template");return s.innerHTML=t,s}};function A(n,t,e=n,s){if(t===x)return t;let i=s!==void 0?e._$Co?.[s]:e._$Cl,r=T(t)?void 0:t._$litDirective$;return i?.constructor!==r&&(i?._$AO?.(!1),r===void 0?i=void 0:(i=new r(n),i._$AT(n,e,s)),s!==void 0?(e._$Co??=[])[s]=i:e._$Cl=i),i!==void 0&&(t=A(n,i._$AS(n,t.values),i,s)),t}var q=class{constructor(t,e){this._$AV=[],this._$AN=void 0,this._$AD=t,this._$AM=e}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(t){let{el:{content:e},parts:s}=this._$AD,i=(t?.creationScope??b).importNode(e,!0);w.currentNode=i;let r=w.nextNode(),a=0,h=0,c=s[0];for(;c!==void 0;){if(a===c.index){let p;c.type===2?p=new L(r,r.nextSibling,this,t):c.type===1?p=new c.ctor(r,c.name,c.strings,this,t):c.type===6&&(p=new G(r,this,t)),this._$AV.push(p),c=s[++h]}a!==c?.index&&(r=w.nextNode(),a++)}return w.currentNode=b,i}p(t){let e=0;for(let s of this._$AV)s!==void 0&&(s.strings!==void 0?(s._$AI(t,s,e),e+=s.strings.length-2):s._$AI(t[e])),e++}},L=class n{get _$AU(){return this._$AM?._$AU??this._$Cv}constructor(t,e,s,i){this.type=2,this._$AH=l,this._$AN=void 0,this._$AA=t,this._$AB=e,this._$AM=s,this.options=i,this._$Cv=i?.isConnected??!0}get parentNode(){let t=this._$AA.parentNode,e=this._$AM;return e!==void 0&&t?.nodeType===11&&(t=e.parentNode),t}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(t,e=this){t=A(this,t,e),T(t)?t===l||t==null||t===""?(this._$AH!==l&&this._$AR(),this._$AH=l):t!==this._$AH&&t!==x&&this._(t):t._$litType$!==void 0?this.$(t):t.nodeType!==void 0?this.T(t):Mt(t)?this.k(t):this._(t)}O(t){return this._$AA.parentNode.insertBefore(t,this._$AB)}T(t){this._$AH!==t&&(this._$AR(),this._$AH=this.O(t))}_(t){this._$AH!==l&&T(this._$AH)?this._$AA.nextSibling.data=t:this.T(b.createTextNode(t)),this._$AH=t}$(t){let{values:e,_$litType$:s}=t,i=typeof s=="number"?this._$AC(t):(s.el===void 0&&(s.el=M.createElement($t(s.h,s.h[0]),this.options)),s);if(this._$AH?._$AD===i)this._$AH.p(e);else{let r=new q(i,this),a=r.u(this.options);r.p(e),this.T(a),this._$AH=r}}_$AC(t){let e=mt.get(t.strings);return e===void 0&&mt.set(t.strings,e=new M(t)),e}k(t){Z(this._$AH)||(this._$AH=[],this._$AR());let e=this._$AH,s,i=0;for(let r of t)i===e.length?e.push(s=new n(this.O(R()),this.O(R()),this,this.options)):s=e[i],s._$AI(r),i++;i<e.length&&(this._$AR(s&&s._$AB.nextSibling,i),e.length=i)}_$AR(t=this._$AA.nextSibling,e){for(this._$AP?.(!1,!0,e);t!==this._$AB;){let s=lt(t).nextSibling;lt(t).remove(),t=s}}setConnected(t){this._$AM===void 0&&(this._$Cv=t,this._$AP?.(t))}},S=class{get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}constructor(t,e,s,i,r){this.type=1,this._$AH=l,this._$AN=void 0,this.element=t,this.name=e,this._$AM=i,this.options=r,s.length>2||s[0]!==""||s[1]!==""?(this._$AH=Array(s.length-1).fill(new String),this.strings=s):this._$AH=l}_$AI(t,e=this,s,i){let r=this.strings,a=!1;if(r===void 0)t=A(this,t,e,0),a=!T(t)||t!==this._$AH&&t!==x,a&&(this._$AH=t);else{let h=t,c,p;for(t=r[0],c=0;c<r.length-1;c++)p=A(this,h[s+c],e,c),p===x&&(p=this._$AH[c]),a||=!T(p)||p!==this._$AH[c],p===l?t=l:t!==l&&(t+=(p??"")+r[c+1]),this._$AH[c]=p}a&&!i&&this.j(t)}j(t){t===l?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,t??"")}},W=class extends S{constructor(){super(...arguments),this.type=3}j(t){this.element[this.name]=t===l?void 0:t}},K=class extends S{constructor(){super(...arguments),this.type=4}j(t){this.element.toggleAttribute(this.name,!!t&&t!==l)}},F=class extends S{constructor(t,e,s,i,r){super(t,e,s,i,r),this.type=5}_$AI(t,e=this){if((t=A(this,t,e,0)??l)===x)return;let s=this._$AH,i=t===l&&s!==l||t.capture!==s.capture||t.once!==s.once||t.passive!==s.passive,r=t!==l&&(s===l||i);i&&this.element.removeEventListener(this.name,this,s),r&&this.element.addEventListener(this.name,this,t),this._$AH=t}handleEvent(t){typeof this._$AH=="function"?this._$AH.call(this.options?.host??this.element,t):this._$AH.handleEvent(t)}},G=class{constructor(t,e,s){this.element=t,this.type=6,this._$AN=void 0,this._$AM=e,this.options=s}get _$AU(){return this._$AM._$AU}_$AI(t){A(this,t)}};var Ut=J.litHtmlPolyfillSupport;Ut?.(M,L),(J.litHtmlVersions??=[]).push("3.3.3");var vt=(n,t,e)=>{let s=e?.renderBefore??t,i=s._$litPart$;if(i===void 0){let r=e?.renderBefore??null;s._$litPart$=i=new L(t.insertBefore(R(),r),r,void 0,e??{})}return i._$AI(n),i};/**
 * @license
 * Copyright 2017 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */var X=globalThis,v=class extends f{constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){let t=super.createRenderRoot();return this.renderOptions.renderBefore??=t.firstChild,t}update(t){let e=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(t),this._$Do=vt(e,this.renderRoot,this.renderOptions)}connectedCallback(){super.connectedCallback(),this._$Do?.setConnected(!0)}disconnectedCallback(){super.disconnectedCallback(),this._$Do?.setConnected(!1)}render(){return x}};v._$litElement$=!0,v.finalized=!0,X.litElementHydrateSupport?.({LitElement:v});var Nt=X.litElementPolyfillSupport;Nt?.({LitElement:v});(X.litElementVersions??=[]).push("4.2.2");/**
 * @license
 * Copyright 2022 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */var Y={en:{live:"Live",no_live:"No live match right now",upcoming:"Upcoming",results:"Results",no_schedule:"No more matches today",no_results:"No result yet today",sets:"Sets",legs:"Legs",set:"Set",leg:"Leg",remaining:"Left",last_visit:"Last visit",first_to:"First to",stats:"Statistics",average:"3-dart average",s180:"180s",s140:"140+",s100:"100+",high_checkout:"Highest checkout",checkout_pct:"Checkout %",unknown:"\u2014",unavailable:"Data unavailable",stale:"Data may be out of date",delayed:"Provider data is delayed",api_problem:"Data provider problem",estimated_thrower:"Probably throwing (estimate)",winner:"Winner",missing_entity:"Entity not found",visits_behind:"Visits are catching up",updated:"Updated"},fr:{live:"En direct",no_live:"Aucun match en cours",upcoming:"\xC0 venir",results:"R\xE9sultats",no_schedule:"Plus de match aujourd'hui",no_results:"Aucun r\xE9sultat aujourd'hui",sets:"Sets",legs:"Legs",set:"Set",leg:"Leg",remaining:"Reste",last_visit:"Derni\xE8re vol\xE9e",first_to:"Premier \xE0",stats:"Statistiques",average:"Moyenne 3 fl\xE9chettes",s180:"180",s140:"140+",s100:"100+",high_checkout:"Meilleur checkout",checkout_pct:"% de checkout",unknown:"\u2014",unavailable:"Donn\xE9es indisponibles",stale:"Donn\xE9es peut-\xEAtre obsol\xE8tes",delayed:"Donn\xE9es du fournisseur retard\xE9es",api_problem:"Probl\xE8me avec le fournisseur de donn\xE9es",estimated_thrower:"Lance probablement (estimation)",winner:"Vainqueur",missing_entity:"Entit\xE9 introuvable",visits_behind:"Vol\xE9es en cours de rattrapage",updated:"Mis \xE0 jour"}};function yt(n,t){let e=(n??"en").split("-")[0];return(Y[e]??Y.en)[t]??Y.en[t]}var wt={title:{en:"Title",fr:"Titre"},live_entity:{en:"Live matches entity",fr:"Entit\xE9 des matchs en direct"},current_entity:{en:"Current match entity",fr:"Entit\xE9 du match en cours"},schedule_entity:{en:"Schedule entity",fr:"Entit\xE9 du programme"},results_entity:{en:"Results entity",fr:"Entit\xE9 des r\xE9sultats"},api_entity:{en:"API status entity",fr:"Entit\xE9 du statut de l'API"},update_entity:{en:"Last update entity",fr:"Entit\xE9 de derni\xE8re mise \xE0 jour"},show_stats:{en:"Show statistics",fr:"Afficher les statistiques"},show_set_board:{en:"Show set board",fr:"Afficher le tableau des sets"},show_schedule:{en:"Show upcoming matches",fr:"Afficher les prochains matchs"},show_results:{en:"Show results",fr:"Afficher les r\xE9sultats"},show_photos:{en:"Show player photos",fr:"Afficher les photos des joueurs"},show_last_visits:{en:"Show last visits",fr:"Afficher les derni\xE8res vol\xE9es"},max_matches:{en:"Max live matches",fr:"Matchs en direct max."},max_schedule:{en:"Max upcoming matches",fr:"Prochains matchs max."},max_results:{en:"Max results",fr:"R\xE9sultats max."}};var kt="0.2.1",Ht={live_entity:"sensor.pdc_darts_live_matches",current_entity:"sensor.pdc_darts_current_match",schedule_entity:"sensor.pdc_darts_today_schedule",results_entity:"sensor.pdc_darts_today_results",api_entity:"sensor.pdc_darts_api_status",update_entity:"sensor.pdc_darts_last_update",show_stats:!0,show_set_board:!0,show_schedule:!0,show_results:!0,show_photos:!0,show_last_visits:!0,max_matches:4,max_schedule:5,max_results:5},Ot=new Set(["ok","delayed","unknown"]),U=new Set(["unavailable"]);function m(n,t=0){return n==null||Number.isNaN(n)?"\u2014":t?n.toFixed(t):String(n)}function tt(n){let t=n?.attributes.matches;return Array.isArray(t)?t:[]}var et=class extends v{static{this.properties={hass:{attribute:!1},_config:{state:!0}}}setConfig(t){if(!t||typeof t!="object")throw new Error("Invalid configuration");this._config={...Ht,...t}}static getStubConfig(){return{title:"PDC Darts"}}static getConfigForm(){let t={entity:{domain:"sensor"}};return{schema:[{name:"title",selector:{text:{}}},{type:"grid",name:"",schema:[{name:"show_stats",selector:{boolean:{}}},{name:"show_set_board",selector:{boolean:{}}},{name:"show_last_visits",selector:{boolean:{}}},{name:"show_photos",selector:{boolean:{}}},{name:"show_schedule",selector:{boolean:{}}},{name:"show_results",selector:{boolean:{}}}]},{type:"grid",name:"",schema:[{name:"max_matches",selector:{number:{min:1,max:10,mode:"box"}}},{name:"max_schedule",selector:{number:{min:0,max:20,mode:"box"}}},{name:"max_results",selector:{number:{min:0,max:20,mode:"box"}}}]},{type:"expandable",name:"",title:"Entities",schema:[{name:"live_entity",selector:t},{name:"current_entity",selector:t},{name:"schedule_entity",selector:t},{name:"results_entity",selector:t},{name:"api_entity",selector:t},{name:"update_entity",selector:t}]}],computeLabel:(e,s)=>{let i=(s?.locale?.language??s?.language??"en").startsWith("fr")?"fr":"en";return wt[e.name]?.[i]??e.name}}}getCardSize(){return 3+Math.min(this._liveMatches().length,this._config?.max_matches??4)*4}getGridOptions(){return{columns:12,min_columns:6,rows:"auto"}}shouldUpdate(t){if(t.has("_config"))return!0;let e=t.get("hass");return!e||!this.hass||!this._config?!0:this._entityIds().some(s=>e.states[s]!==this.hass.states[s])}_entityIds(){let t=this._config;return[t.live_entity,t.current_entity,t.schedule_entity,t.results_entity,t.api_entity,t.update_entity]}_state(t){return this.hass?.states[t]}_t(t){return yt(this.hass?.locale?.language??this.hass?.language,t)}_time(t){if(!t||!this.hass)return"\u2014";let e=new Date(t);if(Number.isNaN(e.getTime()))return"\u2014";try{return new Intl.DateTimeFormat(this.hass.locale?.language??"en",{hour:"2-digit",minute:"2-digit",timeZone:this.hass.config.time_zone}).format(e)}catch{return e.toLocaleTimeString()}}_liveMatches(){if(!this._config)return[];let t=tt(this._state(this._config.live_entity)),s=this._state(this._config.current_entity)?.attributes;return t.map(i=>s&&s.id===i.id?{...i,...s}:i)}render(){if(!this._config||!this.hass)return l;let t=this._config,e=this._state(t.live_entity),s=this._state(t.api_entity),i=this._liveMatches().slice(0,t.max_matches);return o`
      <ha-card>
        <div class="header">
          <div class="title">${t.title??"PDC Darts"}</div>
          ${i.length?o`<span class="live-badge"><span class="dot"></span>${this._t("live")}</span>`:l}
        </div>
        ${this._banners(e,s)}
        ${e?U.has(e.state)?l:i.length?i.map(r=>this._match(r)):o`<div class="empty">${this._t("no_live")}</div>`:o`<div class="notice warning">${this._t("missing_entity")}: ${t.live_entity}</div>`}
        ${t.show_schedule?this._schedule():l}
        ${t.show_results?this._results():l}
      </ha-card>
    `}_banners(t,e){let s=[];if(t&&U.has(t.state)?s.push(o`<div class="notice error">${this._t("unavailable")}</div>`):t?.attributes.stale?s.push(o`<div class="notice warning">${this._t("stale")}</div>`):t?.attributes.provider_delayed&&s.push(o`<div class="notice warning">${this._t("delayed")}</div>`),e&&!Ot.has(e.state)){let i=this._state(this._config.update_entity);s.push(o`<div class="notice error">
          ${this._t("api_problem")} (${e.state})
          ${i&&!U.has(i.state)?o`· ${this._t("updated")} ${this._time(i.state)}`:l}
        </div>`)}return s}_match(t){let e=this._config,s=t.format==="sets",i=t.leg_complete?null:t.next_thrower_estimate??null,r=s?`${this._t("first_to")} ${m(t.sets_to_win)} ${this._t("sets").toLowerCase()}`:t.legs_to_win?`${this._t("first_to")} ${m(t.legs_to_win)} ${this._t("legs").toLowerCase()}`:"",a=t.current_leg!=null?`${s&&t.current_set!=null?`${this._t("set")} ${t.current_set} \xB7 `:""}${this._t("leg")} ${t.current_leg}`:"";return o`
      <section class="match">
        <div class="meta">
          <span class="competition">${t.competition}</span>
          ${t.round?o`<span>· ${t.round}</span>`:l}
          ${r?o`<span>· ${r}</span>`:l}
        </div>
        <div class="board ${s?"sets":"legs"}">
          <div class="head"></div>
          <div class="head name"></div>
          ${s?o`<div class="head">${this._t("sets")}</div>`:l}
          <div class="head">${this._t("legs")}</div>
          <div class="head">${this._t("remaining")}</div>
          ${this._playerRow(t,"home",i)} ${this._playerRow(t,"away",i)}
        </div>
        <div class="sub">
          ${a?o`<span>${a}</span>`:l}
          ${t.visits_behind?o`<span class="warn-text">${this._t("visits_behind")}</span>`:l}
        </div>
        ${e.show_set_board&&s&&t.set_board?.length?this._setBoard(t):l}
        ${e.show_last_visits&&t.visits?.length?this._visits(t):l}
        ${e.show_stats&&t.stats?this._stats(t.stats.home,t.stats.away):l}
      </section>
    `}_playerRow(t,e,s){let i=t[e],r=t.format==="sets",a=e==="home"?t.home_sets:t.away_sets,h=e==="home"?t.home_legs:t.away_legs,c=e==="home"?t.home_remaining:t.away_remaining,p=e==="home"?t.home_last_visit:t.away_last_visit,u=this._config.show_photos?i.photo:null;return o`
      <div class="avatar">
        ${u?o`<img src=${u} alt="" loading="lazy" referrerpolicy="no-referrer" />`:o`<span>${i.name.charAt(0)}</span>`}
      </div>
      <div class="name">
        <span class="player ${t.winner_side===e?"winner":""}">
          ${i.name}
          ${s===e?o`<span class="throw" title=${this._t("estimated_thrower")}>●</span>`:l}
        </span>
        <span class="detail">
          ${[i.country,p!=null?`${this._t("last_visit")}: ${p}`:null].filter(Boolean).join(" \xB7 ")}
        </span>
      </div>
      ${r?o`<div class="num big">${m(a)}</div>`:l}
      <div class="num ${r?"":"big"}">${m(h)}</div>
      <div class="num remaining">${m(c)}</div>
    `}_setBoard(t){let e=t.set_board??[];return o`
      <table class="setboard">
        <tr>
          <th></th>
          ${e.map(s=>o`<th>${this._t("set")} ${s.set}</th>`)}
        </tr>
        ${["home","away"].map(s=>o`<tr>
            <td class="who">${t[s].name}</td>
            ${e.map(i=>{let r=i[s],a=i[s==="home"?"away":"home"],h=i.complete&&r!=null&&a!=null&&r>a;return o`<td class=${h?"won":""}>${m(r)}</td>`})}
          </tr>`)}
      </table>
    `}_visits(t){let e=(t.visits??[]).slice(-6);return o`
      <div class="visits">
        ${e.map(s=>o`<span
              class="chip ${s.side??""} ${s.score===180?"max":""} ${s.checkout?"checkout":""}"
              title="${s.side?t[s.side].name:""}"
              >${m(s.score)}</span
            >`)}
      </div>
    `}_stats(t,e){let i=[["average","average",2],["s180","180s",0],["s140","140_plus",0],["s100","100_plus",0],["high_checkout","high_checkout",0],["checkout_pct","checkout_percentage",1]].filter(([,r])=>t[r]!=null||e[r]!=null);return i.length?o`
      <details class="stats" open>
        <summary>${this._t("stats")}</summary>
        <table>
          ${i.map(([r,a,h])=>o`<tr>
              <td class="num">${m(t[a],h)}</td>
              <td class="label">${this._t(r)}</td>
              <td class="num">${m(e[a],h)}</td>
            </tr>`)}
        </table>
      </details>
    `:o``}_schedule(){let t=this._config,e=this._state(t.schedule_entity);if(!e||U.has(e.state)||t.max_schedule===0)return l;let s=tt(e).slice(0,t.max_schedule);return o`
      <div class="section-title">${this._t("upcoming")}</div>
      ${s.length?o`<ul class="list">
            ${s.map(i=>o`<li>
                <span class="time">${this._time(i.start)}</span>
                <span class="players">${i.home.name} – ${i.away.name}</span>
                <span class="small">${i.round??""}</span>
              </li>`)}
          </ul>`:o`<div class="empty small">${this._t("no_schedule")}</div>`}
    `}_results(){let t=this._config,e=this._state(t.results_entity);if(!e||U.has(e.state)||t.max_results===0)return l;let s=tt(e).slice(0,t.max_results);return o`
      <div class="section-title">${this._t("results")}</div>
      ${s.length?o`<ul class="list">
            ${s.map(i=>o`<li>
                <span class="players">
                  <span class=${i.winner_side==="home"?"winner":""}>${i.home.name}</span>
                  <b class="score">${m(i.home_score)}–${m(i.away_score)}</b>
                  <span class=${i.winner_side==="away"?"winner":""}>${i.away.name}</span>
                </span>
                <span class="small">${i.round??""}</span>
              </li>`)}
          </ul>`:o`<div class="empty small">${this._t("no_results")}</div>`}
    `}static{this.styles=I`
    :host {
      --pdc-accent: var(--primary-color, #03a9f4);
      --pdc-live: var(--error-color, #db4437);
      --pdc-win: var(--success-color, #43a047);
      --pdc-muted: var(--secondary-text-color, #727272);
      --pdc-line: var(--divider-color, rgba(127, 127, 127, 0.25));
      --pdc-soft: var(--secondary-background-color, rgba(127, 127, 127, 0.08));
    }
    ha-card {
      padding: 12px 16px 16px;
      container-type: inline-size;
    }
    .header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      margin-bottom: 8px;
    }
    .title {
      font-size: 1.25em;
      font-weight: 500;
    }
    .live-badge {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      color: var(--pdc-live);
      font-weight: 600;
      font-size: 0.85em;
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }
    .dot {
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: var(--pdc-live);
      animation: pulse 1.6s infinite;
    }
    @keyframes pulse {
      50% {
        opacity: 0.3;
      }
    }
    @media (prefers-reduced-motion: reduce) {
      .dot {
        animation: none;
      }
    }
    .notice {
      border-radius: 8px;
      padding: 6px 10px;
      margin: 6px 0;
      font-size: 0.9em;
    }
    .notice.warning {
      background: color-mix(in srgb, var(--warning-color, #ffa600) 18%, transparent);
    }
    .notice.error {
      background: color-mix(in srgb, var(--error-color, #db4437) 18%, transparent);
    }
    .match {
      border: 1px solid var(--pdc-line);
      border-radius: 12px;
      padding: 10px 12px;
      margin: 10px 0;
    }
    .meta {
      display: flex;
      flex-wrap: wrap;
      gap: 4px;
      color: var(--pdc-muted);
      font-size: 0.85em;
      margin-bottom: 6px;
    }
    .competition {
      color: var(--primary-text-color);
      font-weight: 500;
    }
    .board {
      display: grid;
      align-items: center;
      column-gap: 10px;
      row-gap: 4px;
    }
    .board.sets {
      grid-template-columns: 40px 1fr 48px 48px 56px;
    }
    .board.legs {
      grid-template-columns: 40px 1fr 56px 56px;
    }
    .head {
      font-size: 0.75em;
      color: var(--pdc-muted);
      text-align: center;
      text-transform: uppercase;
    }
    .avatar {
      width: 40px;
      height: 40px;
      border-radius: 50%;
      overflow: hidden;
      background: var(--pdc-soft);
      display: flex;
      align-items: center;
      justify-content: center;
      font-weight: 600;
      color: var(--pdc-muted);
    }
    .avatar img {
      width: 100%;
      height: 100%;
      object-fit: cover;
    }
    .name {
      display: flex;
      flex-direction: column;
      min-width: 0;
    }
    .player {
      font-weight: 500;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .player.winner,
    .winner {
      color: var(--pdc-win);
      font-weight: 600;
    }
    .throw {
      color: var(--pdc-accent);
      font-size: 0.8em;
      margin-left: 4px;
    }
    .detail {
      color: var(--pdc-muted);
      font-size: 0.8em;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .num {
      text-align: center;
      font-variant-numeric: tabular-nums;
      font-size: 1.1em;
    }
    .num.big {
      font-size: 1.6em;
      font-weight: 700;
    }
    .num.remaining {
      color: var(--pdc-accent);
      font-weight: 600;
    }
    .sub {
      display: flex;
      gap: 10px;
      color: var(--pdc-muted);
      font-size: 0.8em;
      margin-top: 6px;
    }
    .warn-text {
      color: var(--warning-color, #ffa600);
    }
    table {
      width: 100%;
      border-collapse: collapse;
      font-variant-numeric: tabular-nums;
    }
    .setboard {
      margin-top: 8px;
      font-size: 0.85em;
    }
    .setboard th {
      color: var(--pdc-muted);
      font-weight: 400;
    }
    .setboard td,
    .setboard th {
      text-align: center;
      padding: 2px 4px;
      border-bottom: 1px solid var(--pdc-line);
    }
    .setboard td.who {
      text-align: left;
      max-width: 10em;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .setboard td.won {
      font-weight: 700;
      color: var(--pdc-win);
    }
    .visits {
      display: flex;
      flex-wrap: wrap;
      gap: 4px;
      margin-top: 8px;
    }
    .chip {
      font-size: 0.8em;
      padding: 2px 8px;
      border-radius: 10px;
      background: var(--pdc-soft);
      font-variant-numeric: tabular-nums;
    }
    .chip.away {
      outline: 1px dashed var(--pdc-line);
    }
    .chip.max {
      background: var(--pdc-live);
      color: var(--text-primary-color, #fff);
    }
    .chip.checkout {
      background: var(--pdc-win);
      color: var(--text-primary-color, #fff);
    }
    .stats {
      margin-top: 8px;
    }
    .stats summary {
      cursor: pointer;
      color: var(--pdc-muted);
      font-size: 0.85em;
    }
    .stats td {
      padding: 3px 4px;
      border-bottom: 1px solid var(--pdc-line);
    }
    .stats td.label {
      text-align: center;
      color: var(--pdc-muted);
      font-size: 0.85em;
    }
    .section-title {
      margin: 14px 0 4px;
      font-weight: 500;
      color: var(--pdc-muted);
      text-transform: uppercase;
      font-size: 0.8em;
      letter-spacing: 0.05em;
    }
    .list {
      list-style: none;
      margin: 0;
      padding: 0;
    }
    .list li {
      display: flex;
      align-items: baseline;
      gap: 8px;
      padding: 5px 0;
      border-bottom: 1px solid var(--pdc-line);
    }
    .list li:last-child {
      border-bottom: none;
    }
    .time {
      font-variant-numeric: tabular-nums;
      color: var(--pdc-accent);
      min-width: 3.2em;
    }
    .players {
      flex: 1;
      min-width: 0;
    }
    .score {
      margin: 0 6px;
      font-variant-numeric: tabular-nums;
    }
    .small {
      font-size: 0.8em;
      color: var(--pdc-muted);
    }
    .empty {
      color: var(--pdc-muted);
      padding: 8px 0;
    }
    @container (max-width: 360px) {
      .board.sets {
        grid-template-columns: 32px 1fr 36px 36px 44px;
        column-gap: 6px;
      }
      .board.legs {
        grid-template-columns: 32px 1fr 44px 44px;
      }
      .avatar {
        width: 32px;
        height: 32px;
      }
      .num.big {
        font-size: 1.3em;
      }
      .list li {
        flex-wrap: wrap;
      }
    }
  `}};customElements.get("pdc-darts-card")||(customElements.define("pdc-darts-card",et),console.info(`%c PDC-DARTS-CARD %c v${kt} `,"background:#c62828;color:#fff",""));window.customCards=window.customCards??[];window.customCards.some(n=>n.type==="pdc-darts-card")||window.customCards.push({type:"pdc-darts-card",name:"PDC Darts card",description:"Live PDC darts scores, statistics, schedule and results.",preview:!0});export{et as PdcDartsCard};
