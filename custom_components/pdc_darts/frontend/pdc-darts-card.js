/**
 * @license
 * Copyright 2019 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */var U=globalThis,H=U.ShadowRoot&&(U.ShadyCSS===void 0||U.ShadyCSS.nativeShadow)&&"adoptedStyleSheets"in Document.prototype&&"replace"in CSSStyleSheet.prototype,D=Symbol(),st=new WeakMap,E=class{constructor(t,e,s){if(this._$cssResult$=!0,s!==D)throw Error("CSSResult is not constructable. Use `unsafeCSS` or `css` instead.");this.cssText=t,this.t=e}get styleSheet(){let t=this.o,e=this.t;if(H&&t===void 0){let s=e!==void 0&&e.length===1;s&&(t=st.get(e)),t===void 0&&((this.o=t=new CSSStyleSheet).replaceSync(this.cssText),s&&st.set(e,t))}return t}toString(){return this.cssText}},it=r=>new E(typeof r=="string"?r:r+"",void 0,D),j=(r,...t)=>{let e=r.length===1?r[0]:t.reduce((s,i,n)=>s+(a=>{if(a._$cssResult$===!0)return a.cssText;if(typeof a=="number")return a;throw Error("Value passed to 'css' function must be a 'css' function result: "+a+". Use 'unsafeCSS' to pass non-literal values, but take care to ensure page security.")})(i)+r[n+1],r[0]);return new E(e,r,D)},rt=(r,t)=>{if(H)r.adoptedStyleSheets=t.map(e=>e instanceof CSSStyleSheet?e:e.styleSheet);else for(let e of t){let s=document.createElement("style"),i=U.litNonce;i!==void 0&&s.setAttribute("nonce",i),s.textContent=e.cssText,r.appendChild(s)}},I=H?r=>r:r=>r instanceof CSSStyleSheet?(t=>{let e="";for(let s of t.cssRules)e+=s.cssText;return it(e)})(r):r;/**
 * @license
 * Copyright 2017 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */var{is:wt,defineProperty:At,getOwnPropertyDescriptor:St,getOwnPropertyNames:Et,getOwnPropertySymbols:Ct,getPrototypeOf:kt}=Object,O=globalThis,nt=O.trustedTypes,Pt=nt?nt.emptyScript:"",Rt=O.reactiveElementPolyfillSupport,C=(r,t)=>r,B={toAttribute(r,t){switch(t){case Boolean:r=r?Pt:null;break;case Object:case Array:r=r==null?r:JSON.stringify(r)}return r},fromAttribute(r,t){let e=r;switch(t){case Boolean:e=r!==null;break;case Number:e=r===null?null:Number(r);break;case Object:case Array:try{e=JSON.parse(r)}catch{e=null}}return e}},ot=(r,t)=>!wt(r,t),at={attribute:!0,type:String,converter:B,reflect:!1,useDefault:!1,hasChanged:ot};Symbol.metadata??=Symbol("metadata"),O.litPropertyMetadata??=new WeakMap;var g=class extends HTMLElement{static addInitializer(t){this._$Ei(),(this.l??=[]).push(t)}static get observedAttributes(){return this.finalize(),this._$Eh&&[...this._$Eh.keys()]}static createProperty(t,e=at){if(e.state&&(e.attribute=!1),this._$Ei(),this.prototype.hasOwnProperty(t)&&((e=Object.create(e)).wrapped=!0),this.elementProperties.set(t,e),!e.noAccessor){let s=Symbol(),i=this.getPropertyDescriptor(t,s,e);i!==void 0&&At(this.prototype,t,i)}}static getPropertyDescriptor(t,e,s){let{get:i,set:n}=St(this.prototype,t)??{get(){return this[e]},set(a){this[e]=a}};return{get:i,set(a){let d=i?.call(this);n?.call(this,a),this.requestUpdate(t,d,s)},configurable:!0,enumerable:!0}}static getPropertyOptions(t){return this.elementProperties.get(t)??at}static _$Ei(){if(this.hasOwnProperty(C("elementProperties")))return;let t=kt(this);t.finalize(),t.l!==void 0&&(this.l=[...t.l]),this.elementProperties=new Map(t.elementProperties)}static finalize(){if(this.hasOwnProperty(C("finalized")))return;if(this.finalized=!0,this._$Ei(),this.hasOwnProperty(C("properties"))){let e=this.properties,s=[...Et(e),...Ct(e)];for(let i of s)this.createProperty(i,e[i])}let t=this[Symbol.metadata];if(t!==null){let e=litPropertyMetadata.get(t);if(e!==void 0)for(let[s,i]of e)this.elementProperties.set(s,i)}this._$Eh=new Map;for(let[e,s]of this.elementProperties){let i=this._$Eu(e,s);i!==void 0&&this._$Eh.set(i,e)}this.elementStyles=this.finalizeStyles(this.styles)}static finalizeStyles(t){let e=[];if(Array.isArray(t)){let s=new Set(t.flat(1/0).reverse());for(let i of s)e.unshift(I(i))}else t!==void 0&&e.push(I(t));return e}static _$Eu(t,e){let s=e.attribute;return s===!1?void 0:typeof s=="string"?s:typeof t=="string"?t.toLowerCase():void 0}constructor(){super(),this._$Ep=void 0,this.isUpdatePending=!1,this.hasUpdated=!1,this._$Em=null,this._$Ev()}_$Ev(){this._$ES=new Promise(t=>this.enableUpdating=t),this._$AL=new Map,this._$E_(),this.requestUpdate(),this.constructor.l?.forEach(t=>t(this))}addController(t){(this._$EO??=new Set).add(t),this.renderRoot!==void 0&&this.isConnected&&t.hostConnected?.()}removeController(t){this._$EO?.delete(t)}_$E_(){let t=new Map,e=this.constructor.elementProperties;for(let s of e.keys())this.hasOwnProperty(s)&&(t.set(s,this[s]),delete this[s]);t.size>0&&(this._$Ep=t)}createRenderRoot(){let t=this.shadowRoot??this.attachShadow(this.constructor.shadowRootOptions);return rt(t,this.constructor.elementStyles),t}connectedCallback(){this.renderRoot??=this.createRenderRoot(),this.enableUpdating(!0),this._$EO?.forEach(t=>t.hostConnected?.())}enableUpdating(t){}disconnectedCallback(){this._$EO?.forEach(t=>t.hostDisconnected?.())}attributeChangedCallback(t,e,s){this._$AK(t,s)}_$ET(t,e){let s=this.constructor.elementProperties.get(t),i=this.constructor._$Eu(t,s);if(i!==void 0&&s.reflect===!0){let n=(s.converter?.toAttribute!==void 0?s.converter:B).toAttribute(e,s.type);this._$Em=t,n==null?this.removeAttribute(i):this.setAttribute(i,n),this._$Em=null}}_$AK(t,e){let s=this.constructor,i=s._$Eh.get(t);if(i!==void 0&&this._$Em!==i){let n=s.getPropertyOptions(i),a=typeof n.converter=="function"?{fromAttribute:n.converter}:n.converter?.fromAttribute!==void 0?n.converter:B;this._$Em=i;let d=a.fromAttribute(e,n.type);this[i]=d??this._$Ej?.get(i)??d,this._$Em=null}}requestUpdate(t,e,s,i=!1,n){if(t!==void 0){let a=this.constructor;if(i===!1&&(n=this[t]),s??=a.getPropertyOptions(t),!((s.hasChanged??ot)(n,e)||s.useDefault&&s.reflect&&n===this._$Ej?.get(t)&&!this.hasAttribute(a._$Eu(t,s))))return;this.C(t,e,s)}this.isUpdatePending===!1&&(this._$ES=this._$EP())}C(t,e,{useDefault:s,reflect:i,wrapped:n},a){s&&!(this._$Ej??=new Map).has(t)&&(this._$Ej.set(t,a??e??this[t]),n!==!0||a!==void 0)||(this._$AL.has(t)||(this.hasUpdated||s||(e=void 0),this._$AL.set(t,e)),i===!0&&this._$Em!==t&&(this._$Eq??=new Set).add(t))}async _$EP(){this.isUpdatePending=!0;try{await this._$ES}catch(e){Promise.reject(e)}let t=this.scheduleUpdate();return t!=null&&await t,!this.isUpdatePending}scheduleUpdate(){return this.performUpdate()}performUpdate(){if(!this.isUpdatePending)return;if(!this.hasUpdated){if(this.renderRoot??=this.createRenderRoot(),this._$Ep){for(let[i,n]of this._$Ep)this[i]=n;this._$Ep=void 0}let s=this.constructor.elementProperties;if(s.size>0)for(let[i,n]of s){let{wrapped:a}=n,d=this[i];a!==!0||this._$AL.has(i)||d===void 0||this.C(i,void 0,n,d)}}let t=!1,e=this._$AL;try{t=this.shouldUpdate(e),t?(this.willUpdate(e),this._$EO?.forEach(s=>s.hostUpdate?.()),this.update(e)):this._$EM()}catch(s){throw t=!1,this._$EM(),s}t&&this._$AE(e)}willUpdate(t){}_$AE(t){this._$EO?.forEach(e=>e.hostUpdated?.()),this.hasUpdated||(this.hasUpdated=!0,this.firstUpdated(t)),this.updated(t)}_$EM(){this._$AL=new Map,this.isUpdatePending=!1}get updateComplete(){return this.getUpdateComplete()}getUpdateComplete(){return this._$ES}shouldUpdate(t){return!0}update(t){this._$Eq&&=this._$Eq.forEach(e=>this._$ET(e,this[e])),this._$EM()}updated(t){}firstUpdated(t){}};g.elementStyles=[],g.shadowRootOptions={mode:"open"},g[C("elementProperties")]=new Map,g[C("finalized")]=new Map,Rt?.({ReactiveElement:g}),(O.reactiveElementVersions??=[]).push("2.1.2");/**
 * @license
 * Copyright 2017 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */var J=globalThis,lt=r=>r,z=J.trustedTypes,ct=z?z.createPolicy("lit-html",{createHTML:r=>r}):void 0,mt="$lit$",v=`lit$${Math.random().toFixed(9).slice(2)}$`,gt="?"+v,Mt=`<${gt}>`,x=document,P=()=>x.createComment(""),R=r=>r===null||typeof r!="object"&&typeof r!="function",Z=Array.isArray,Tt=r=>Z(r)||typeof r?.[Symbol.iterator]=="function",V=`[ 	
\f\r]`,k=/<(?:(!--|\/[^a-zA-Z])|(\/?[a-zA-Z][^>\s]*)|(\/?$))/g,dt=/-->/g,ht=/>/g,y=RegExp(`>|${V}(?:([^\\s"'>=/]+)(${V}*=${V}*(?:[^ 	
\f\r"'\`<>=]|("|')|))|$)`,"g"),pt=/'/g,ut=/"/g,_t=/^(?:script|style|textarea|title)$/i,Q=r=>(t,...e)=>({_$litType$:r,strings:t,values:e}),l=Q(1),Vt=Q(2),Ft=Q(3),w=Symbol.for("lit-noChange"),c=Symbol.for("lit-nothing"),ft=new WeakMap,b=x.createTreeWalker(x,129);function vt(r,t){if(!Z(r)||!r.hasOwnProperty("raw"))throw Error("invalid template strings array");return ct!==void 0?ct.createHTML(t):t}var Lt=(r,t)=>{let e=r.length-1,s=[],i,n=t===2?"<svg>":t===3?"<math>":"",a=k;for(let d=0;d<e;d++){let o=r[d],h,u,p=-1,m=0;for(;m<o.length&&(a.lastIndex=m,u=a.exec(o),u!==null);)m=a.lastIndex,a===k?u[1]==="!--"?a=dt:u[1]!==void 0?a=ht:u[2]!==void 0?(_t.test(u[2])&&(i=RegExp("</"+u[2],"g")),a=y):u[3]!==void 0&&(a=y):a===y?u[0]===">"?(a=i??k,p=-1):u[1]===void 0?p=-2:(p=a.lastIndex-u[2].length,h=u[1],a=u[3]===void 0?y:u[3]==='"'?ut:pt):a===ut||a===pt?a=y:a===dt||a===ht?a=k:(a=y,i=void 0);let _=a===y&&r[d+1].startsWith("/>")?" ":"";n+=a===k?o+Mt:p>=0?(s.push(h),o.slice(0,p)+mt+o.slice(p)+v+_):o+v+(p===-2?d:_)}return[vt(r,n+(r[e]||"<?>")+(t===2?"</svg>":t===3?"</math>":"")),s]},M=class r{constructor({strings:t,_$litType$:e},s){let i;this.parts=[];let n=0,a=0,d=t.length-1,o=this.parts,[h,u]=Lt(t,e);if(this.el=r.createElement(h,s),b.currentNode=this.el.content,e===2||e===3){let p=this.el.content.firstChild;p.replaceWith(...p.childNodes)}for(;(i=b.nextNode())!==null&&o.length<d;){if(i.nodeType===1){if(i.hasAttributes())for(let p of i.getAttributeNames())if(p.endsWith(mt)){let m=u[a++],_=i.getAttribute(p).split(v),N=/([.?@])?(.*)/.exec(m);o.push({type:1,index:n,name:N[2],strings:_,ctor:N[1]==="."?q:N[1]==="?"?W:N[1]==="@"?K:S}),i.removeAttribute(p)}else p.startsWith(v)&&(o.push({type:6,index:n}),i.removeAttribute(p));if(_t.test(i.tagName)){let p=i.textContent.split(v),m=p.length-1;if(m>0){i.textContent=z?z.emptyScript:"";for(let _=0;_<m;_++)i.append(p[_],P()),b.nextNode(),o.push({type:2,index:++n});i.append(p[m],P())}}}else if(i.nodeType===8)if(i.data===gt)o.push({type:2,index:n});else{let p=-1;for(;(p=i.data.indexOf(v,p+1))!==-1;)o.push({type:7,index:n}),p+=v.length-1}n++}}static createElement(t,e){let s=x.createElement("template");return s.innerHTML=t,s}};function A(r,t,e=r,s){if(t===w)return t;let i=s!==void 0?e._$Co?.[s]:e._$Cl,n=R(t)?void 0:t._$litDirective$;return i?.constructor!==n&&(i?._$AO?.(!1),n===void 0?i=void 0:(i=new n(r),i._$AT(r,e,s)),s!==void 0?(e._$Co??=[])[s]=i:e._$Cl=i),i!==void 0&&(t=A(r,i._$AS(r,t.values),i,s)),t}var F=class{constructor(t,e){this._$AV=[],this._$AN=void 0,this._$AD=t,this._$AM=e}get parentNode(){return this._$AM.parentNode}get _$AU(){return this._$AM._$AU}u(t){let{el:{content:e},parts:s}=this._$AD,i=(t?.creationScope??x).importNode(e,!0);b.currentNode=i;let n=b.nextNode(),a=0,d=0,o=s[0];for(;o!==void 0;){if(a===o.index){let h;o.type===2?h=new T(n,n.nextSibling,this,t):o.type===1?h=new o.ctor(n,o.name,o.strings,this,t):o.type===6&&(h=new G(n,this,t)),this._$AV.push(h),o=s[++d]}a!==o?.index&&(n=b.nextNode(),a++)}return b.currentNode=x,i}p(t){let e=0;for(let s of this._$AV)s!==void 0&&(s.strings!==void 0?(s._$AI(t,s,e),e+=s.strings.length-2):s._$AI(t[e])),e++}},T=class r{get _$AU(){return this._$AM?._$AU??this._$Cv}constructor(t,e,s,i){this.type=2,this._$AH=c,this._$AN=void 0,this._$AA=t,this._$AB=e,this._$AM=s,this.options=i,this._$Cv=i?.isConnected??!0}get parentNode(){let t=this._$AA.parentNode,e=this._$AM;return e!==void 0&&t?.nodeType===11&&(t=e.parentNode),t}get startNode(){return this._$AA}get endNode(){return this._$AB}_$AI(t,e=this){t=A(this,t,e),R(t)?t===c||t==null||t===""?(this._$AH!==c&&this._$AR(),this._$AH=c):t!==this._$AH&&t!==w&&this._(t):t._$litType$!==void 0?this.$(t):t.nodeType!==void 0?this.T(t):Tt(t)?this.k(t):this._(t)}O(t){return this._$AA.parentNode.insertBefore(t,this._$AB)}T(t){this._$AH!==t&&(this._$AR(),this._$AH=this.O(t))}_(t){this._$AH!==c&&R(this._$AH)?this._$AA.nextSibling.data=t:this.T(x.createTextNode(t)),this._$AH=t}$(t){let{values:e,_$litType$:s}=t,i=typeof s=="number"?this._$AC(t):(s.el===void 0&&(s.el=M.createElement(vt(s.h,s.h[0]),this.options)),s);if(this._$AH?._$AD===i)this._$AH.p(e);else{let n=new F(i,this),a=n.u(this.options);n.p(e),this.T(a),this._$AH=n}}_$AC(t){let e=ft.get(t.strings);return e===void 0&&ft.set(t.strings,e=new M(t)),e}k(t){Z(this._$AH)||(this._$AH=[],this._$AR());let e=this._$AH,s,i=0;for(let n of t)i===e.length?e.push(s=new r(this.O(P()),this.O(P()),this,this.options)):s=e[i],s._$AI(n),i++;i<e.length&&(this._$AR(s&&s._$AB.nextSibling,i),e.length=i)}_$AR(t=this._$AA.nextSibling,e){for(this._$AP?.(!1,!0,e);t!==this._$AB;){let s=lt(t).nextSibling;lt(t).remove(),t=s}}setConnected(t){this._$AM===void 0&&(this._$Cv=t,this._$AP?.(t))}},S=class{get tagName(){return this.element.tagName}get _$AU(){return this._$AM._$AU}constructor(t,e,s,i,n){this.type=1,this._$AH=c,this._$AN=void 0,this.element=t,this.name=e,this._$AM=i,this.options=n,s.length>2||s[0]!==""||s[1]!==""?(this._$AH=Array(s.length-1).fill(new String),this.strings=s):this._$AH=c}_$AI(t,e=this,s,i){let n=this.strings,a=!1;if(n===void 0)t=A(this,t,e,0),a=!R(t)||t!==this._$AH&&t!==w,a&&(this._$AH=t);else{let d=t,o,h;for(t=n[0],o=0;o<n.length-1;o++)h=A(this,d[s+o],e,o),h===w&&(h=this._$AH[o]),a||=!R(h)||h!==this._$AH[o],h===c?t=c:t!==c&&(t+=(h??"")+n[o+1]),this._$AH[o]=h}a&&!i&&this.j(t)}j(t){t===c?this.element.removeAttribute(this.name):this.element.setAttribute(this.name,t??"")}},q=class extends S{constructor(){super(...arguments),this.type=3}j(t){this.element[this.name]=t===c?void 0:t}},W=class extends S{constructor(){super(...arguments),this.type=4}j(t){this.element.toggleAttribute(this.name,!!t&&t!==c)}},K=class extends S{constructor(t,e,s,i,n){super(t,e,s,i,n),this.type=5}_$AI(t,e=this){if((t=A(this,t,e,0)??c)===w)return;let s=this._$AH,i=t===c&&s!==c||t.capture!==s.capture||t.once!==s.once||t.passive!==s.passive,n=t!==c&&(s===c||i);i&&this.element.removeEventListener(this.name,this,s),n&&this.element.addEventListener(this.name,this,t),this._$AH=t}handleEvent(t){typeof this._$AH=="function"?this._$AH.call(this.options?.host??this.element,t):this._$AH.handleEvent(t)}},G=class{constructor(t,e,s){this.element=t,this.type=6,this._$AN=void 0,this._$AM=e,this.options=s}get _$AU(){return this._$AM._$AU}_$AI(t){A(this,t)}};var Nt=J.litHtmlPolyfillSupport;Nt?.(M,T),(J.litHtmlVersions??=[]).push("3.3.3");var $t=(r,t,e)=>{let s=e?.renderBefore??t,i=s._$litPart$;if(i===void 0){let n=e?.renderBefore??null;s._$litPart$=i=new T(t.insertBefore(P(),n),n,void 0,e??{})}return i._$AI(r),i};/**
 * @license
 * Copyright 2017 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */var X=globalThis,$=class extends g{constructor(){super(...arguments),this.renderOptions={host:this},this._$Do=void 0}createRenderRoot(){let t=super.createRenderRoot();return this.renderOptions.renderBefore??=t.firstChild,t}update(t){let e=this.render();this.hasUpdated||(this.renderOptions.isConnected=this.isConnected),super.update(t),this._$Do=$t(e,this.renderRoot,this.renderOptions)}connectedCallback(){super.connectedCallback(),this._$Do?.setConnected(!0)}disconnectedCallback(){super.disconnectedCallback(),this._$Do?.setConnected(!1)}render(){return w}};$._$litElement$=!0,$.finalized=!0,X.litElementHydrateSupport?.({LitElement:$});var Ut=X.litElementPolyfillSupport;Ut?.({LitElement:$});(X.litElementVersions??=[]).push("4.2.2");/**
 * @license
 * Copyright 2022 Google LLC
 * SPDX-License-Identifier: BSD-3-Clause
 */var Y={en:{live:"Live",no_live:"No live match right now",upcoming:"Upcoming",results:"Results",no_schedule:"No more matches today",no_results:"No result yet today",sets:"Sets",legs:"Legs",set:"Set",leg:"Leg",remaining:"Left",last_visit:"Last visit",first_to:"First to",stats:"Statistics",average:"3-dart average",s180:"180s",s140:"140+",s100:"100+",high_checkout:"Highest checkout",checkout_pct:"Checkout %",unknown:"\u2014",unavailable:"Data unavailable",stale:"Data may be out of date",delayed:"Provider data is delayed",api_problem:"Data provider problem",estimated_thrower:"Probably throwing (estimate)",winner:"Winner",missing_entity:"Entity not found",visits_behind:"Visits are catching up",updated:"Updated",favorite:"Favourite player",no_favorite_live:"No favourite playing right now"},fr:{live:"En direct",no_live:"Aucun match en cours",upcoming:"\xC0 venir",results:"R\xE9sultats",no_schedule:"Plus de match aujourd'hui",no_results:"Aucun r\xE9sultat aujourd'hui",sets:"Sets",legs:"Legs",set:"Set",leg:"Leg",remaining:"Reste",last_visit:"Derni\xE8re vol\xE9e",first_to:"Premier \xE0",stats:"Statistiques",average:"Moyenne 3 fl\xE9chettes",s180:"180",s140:"140+",s100:"100+",high_checkout:"Meilleur checkout",checkout_pct:"% de checkout",unknown:"\u2014",unavailable:"Donn\xE9es indisponibles",stale:"Donn\xE9es peut-\xEAtre obsol\xE8tes",delayed:"Donn\xE9es du fournisseur retard\xE9es",api_problem:"Probl\xE8me avec le fournisseur de donn\xE9es",estimated_thrower:"Lance probablement (estimation)",winner:"Vainqueur",missing_entity:"Entit\xE9 introuvable",visits_behind:"Vol\xE9es en cours de rattrapage",updated:"Mis \xE0 jour",favorite:"Joueur favori",no_favorite_live:"Aucun favori en cours de match"}};function yt(r,t){let e=(r??"en").split("-")[0];return(Y[e]??Y.en)[t]??Y.en[t]}var bt={title:{en:"Title",fr:"Titre"},live_entity:{en:"Live matches entity",fr:"Entit\xE9 des matchs en direct"},current_entity:{en:"Current match entity",fr:"Entit\xE9 du match en cours"},schedule_entity:{en:"Schedule entity",fr:"Entit\xE9 du programme"},results_entity:{en:"Results entity",fr:"Entit\xE9 des r\xE9sultats"},api_entity:{en:"API status entity",fr:"Entit\xE9 du statut de l'API"},update_entity:{en:"Last update entity",fr:"Entit\xE9 de derni\xE8re mise \xE0 jour"},show_stats:{en:"Show statistics",fr:"Afficher les statistiques"},show_set_board:{en:"Show set board",fr:"Afficher le tableau des sets"},show_schedule:{en:"Show upcoming matches",fr:"Afficher les prochains matchs"},show_results:{en:"Show results",fr:"Afficher les r\xE9sultats"},show_photos:{en:"Show player photos",fr:"Afficher les photos des joueurs"},show_last_visits:{en:"Show last visits",fr:"Afficher les derni\xE8res vol\xE9es"},max_matches:{en:"Max live matches",fr:"Matchs en direct max."},max_schedule:{en:"Max upcoming matches",fr:"Prochains matchs max."},max_results:{en:"Max results",fr:"R\xE9sultats max."},highlight_favorites:{en:"Highlight favourites (\u2605)",fr:"Mettre en avant les favoris (\u2605)"},favorites_only:{en:"Favourites' matches only",fr:"Matchs des favoris uniquement"}};var Ht="0.3.2",Ot={live_entity:"sensor.pdc_darts_live_matches",current_entity:"sensor.pdc_darts_current_match",schedule_entity:"sensor.pdc_darts_today_schedule",results_entity:"sensor.pdc_darts_today_results",api_entity:"sensor.pdc_darts_api_status",update_entity:"sensor.pdc_darts_last_update",show_stats:!0,show_set_board:!0,show_schedule:!0,show_results:!0,show_photos:!0,show_last_visits:!0,max_matches:4,max_schedule:5,max_results:5,highlight_favorites:!0,favorites_only:!1},zt=new Set(["ok","delayed","unknown"]),L=new Set(["unavailable"]);function f(r,t=0){return r==null||Number.isNaN(r)?"\u2014":t?r.toFixed(t):String(r)}function tt(r){let t=r?.attributes.matches;return Array.isArray(t)?t:[]}function xt(r){return!!(r.home?.favorite||r.away?.favorite)}var et=class extends ${static{this.properties={hass:{attribute:!1},_config:{state:!0}}}setConfig(t){if(!t||typeof t!="object")throw new Error("Invalid configuration");this._config={...Ot,...t}}static getStubConfig(){return{title:"PDC Darts"}}static getConfigForm(){let t={entity:{domain:"sensor"}};return{schema:[{name:"title",selector:{text:{}}},{type:"grid",name:"",schema:[{name:"show_stats",selector:{boolean:{}}},{name:"show_set_board",selector:{boolean:{}}},{name:"show_last_visits",selector:{boolean:{}}},{name:"show_photos",selector:{boolean:{}}},{name:"show_schedule",selector:{boolean:{}}},{name:"show_results",selector:{boolean:{}}},{name:"highlight_favorites",selector:{boolean:{}}},{name:"favorites_only",selector:{boolean:{}}}]},{type:"grid",name:"",schema:[{name:"max_matches",selector:{number:{min:1,max:10,mode:"box"}}},{name:"max_schedule",selector:{number:{min:0,max:20,mode:"box"}}},{name:"max_results",selector:{number:{min:0,max:20,mode:"box"}}}]},{type:"expandable",name:"",title:"Entities",schema:[{name:"live_entity",selector:t},{name:"current_entity",selector:t},{name:"schedule_entity",selector:t},{name:"results_entity",selector:t},{name:"api_entity",selector:t},{name:"update_entity",selector:t}]}],computeLabel:(e,s)=>{let i=(s?.locale?.language??s?.language??"en").startsWith("fr")?"fr":"en";return bt[e.name]?.[i]??e.name}}}getCardSize(){return 3+Math.min(this._liveMatches().length,this._config?.max_matches??4)*4}getGridOptions(){return{columns:12,min_columns:6,rows:"auto"}}shouldUpdate(t){if(t.has("_config"))return!0;let e=t.get("hass");return!e||!this.hass||!this._config?!0:this._entityIds().some(s=>e.states[s]!==this.hass.states[s])}_entityIds(){let t=this._config;return[t.live_entity,t.current_entity,t.schedule_entity,t.results_entity,t.api_entity,t.update_entity]}_state(t){return this.hass?.states[t]}_t(t){return yt(this.hass?.locale?.language??this.hass?.language,t)}_time(t){if(!t||!this.hass)return"\u2014";let e=new Date(t);if(Number.isNaN(e.getTime()))return"\u2014";try{return new Intl.DateTimeFormat(this.hass.locale?.language??"en",{hour:"2-digit",minute:"2-digit",timeZone:this.hass.config.time_zone}).format(e)}catch{return e.toLocaleTimeString()}}_liveMatches(){if(!this._config)return[];let t=tt(this._state(this._config.live_entity)),s=this._state(this._config.current_entity)?.attributes;return this._onlyFavorites(t.map(i=>s&&s.id===i.id?{...i,...s}:i))}_onlyFavorites(t){return this._config?.favorites_only?t.filter(xt):t}_star(t){return t&&this._config.highlight_favorites?l`<span class="fav" title=${this._t("favorite")}>★</span>`:c}render(){if(!this._config||!this.hass)return c;let t=this._config,e=this._state(t.live_entity),s=this._state(t.api_entity),i=this._liveMatches().slice(0,t.max_matches);return l`
      <ha-card>
        <div class="header">
          <div class="title">
            <span class="logo"><ha-icon icon="mdi:bullseye-arrow"></ha-icon></span>
            ${t.title??"PDC Darts"}
          </div>
          ${i.length?l`<span class="live-badge"><span class="dot"></span>${this._t("live")}</span>`:c}
        </div>
        ${this._banners(e,s)}
        ${e?L.has(e.state)?c:i.length?i.map(n=>this._match(n)):l`<div class="empty">
                  ${this._t(t.favorites_only?"no_favorite_live":"no_live")}
                </div>`:l`<div class="notice warning">${this._t("missing_entity")}: ${t.live_entity}</div>`}
        ${t.show_schedule?this._schedule():c}
        ${t.show_results?this._results():c}
      </ha-card>
    `}_banners(t,e){let s=[];if(t&&L.has(t.state)?s.push(l`<div class="notice error">${this._t("unavailable")}</div>`):t?.attributes.stale?s.push(l`<div class="notice warning">${this._t("stale")}</div>`):t?.attributes.provider_delayed&&s.push(l`<div class="notice warning">${this._t("delayed")}</div>`),e&&!zt.has(e.state)){let i=this._state(this._config.update_entity);s.push(l`<div class="notice error">
          ${this._t("api_problem")} (${e.state})
          ${i&&!L.has(i.state)?l`· ${this._t("updated")} ${this._time(i.state)}`:c}
        </div>`)}return s}_match(t){let e=this._config,s=t.format==="sets",i=t.leg_complete?null:t.next_thrower_estimate??null,n=s?`${this._t("first_to")} ${f(t.sets_to_win)} ${this._t("sets").toLowerCase()}`:t.legs_to_win?`${this._t("first_to")} ${f(t.legs_to_win)} ${this._t("legs").toLowerCase()}`:"",a=t.current_leg!=null?`${s&&t.current_set!=null?`${this._t("set")} ${t.current_set} \xB7 `:""}${this._t("leg")} ${t.current_leg}`:"";return l`
      <section
        class="match ${e.highlight_favorites&&xt(t)?"favorite":""}"
      >
        <div class="meta">
          <span class="competition">${t.competition}</span>
          ${t.round?l`<span class="tag">${t.round}</span>`:c}
          ${n?l`<span class="tag ghost">${n}</span>`:c}
        </div>
        <div class="board ${s?"sets":"legs"}">
          <div class="row head-row">
            <div></div>
            <div></div>
            ${s?l`<div class="head">${this._t("sets")}</div>`:c}
            <div class="head">${this._t("legs")}</div>
            <div class="head">${this._t("remaining")}</div>
          </div>
          ${this._playerRow(t,"home",i)} ${this._playerRow(t,"away",i)}
        </div>
        ${a||t.visits_behind?l`<div class="sub">
              ${a?l`<span class="progress">${a}</span>`:c}
              ${t.visits_behind?l`<span class="warn-text">${this._t("visits_behind")}</span>`:c}
            </div>`:c}
        ${e.show_set_board&&s&&t.set_board?.length?this._setBoard(t):c}
        ${e.show_last_visits&&t.visits?.length?this._visits(t):c}
        ${e.show_stats&&t.stats?this._stats(t.stats.home,t.stats.away):c}
      </section>
    `}_playerRow(t,e,s){let i=t[e],n=t.format==="sets",a=e==="home"?t.home_sets:t.away_sets,d=e==="home"?t.home_legs:t.away_legs,o=e==="home"?t.home_remaining:t.away_remaining,h=e==="home"?t.home_last_visit:t.away_last_visit,u=this._config.show_photos?i.photo:null,p=["row","player-row",s===e?"throwing":"",t.winner_side===e?"won":"",t.winner_side&&t.winner_side!==e?"lost":""].join(" ");return l`<div class=${p}>
      <div class="avatar">
        ${u?l`<img src=${u} alt="" loading="lazy" referrerpolicy="no-referrer" />`:l`<span>${i.name.charAt(0)}</span>`}
      </div>
      <div class="name">
        <span class="player ${t.winner_side===e?"winner":""}">
          ${i.name}${this._star(i.favorite)}
          ${s===e?l`<span class="throw" title=${this._t("estimated_thrower")}>●</span>`:c}
        </span>
        <span class="detail">
          ${[i.country,h!=null?`${this._t("last_visit")}: ${h}`:null].filter(Boolean).join(" \xB7 ")}
        </span>
      </div>
      ${n?l`<div class="num big"><span>${f(a)}</span></div>`:c}
      <div class="num ${n?"":"big"}"><span>${f(d)}</span></div>
      <div class="num remaining"><span>${f(o)}</span></div>
    </div>`}_setBoard(t){let e=t.set_board??[];return l`
      <table class="setboard">
        <tr>
          <th></th>
          ${e.map(s=>l`<th>${this._t("set")} ${s.set}</th>`)}
        </tr>
        ${["home","away"].map(s=>l`<tr>
            <td class="who">${t[s].name}</td>
            ${e.map(i=>{let n=i[s],a=i[s==="home"?"away":"home"],d=i.complete&&n!=null&&a!=null&&n>a;return l`<td class=${d?"won":""}>${f(n)}</td>`})}
          </tr>`)}
      </table>
    `}_visits(t){let e=(t.visits??[]).slice(-6);return l`
      <div class="visits">
        ${e.map(s=>l`<span
              class="chip ${s.side??""} ${s.score===180?"max":""} ${s.checkout?"checkout":""}"
              title="${s.side?t[s.side].name:""}"
              >${f(s.score)}</span
            >`)}
      </div>
    `}_stats(t,e){let i=[["average","average",2],["s180","180s",0],["s140","140_plus",0],["s100","100_plus",0],["high_checkout","high_checkout",0],["checkout_pct","checkout_percentage",1]].filter(([,n])=>t[n]!=null||e[n]!=null);return i.length?l`
      <details class="stats" open>
        <summary>${this._t("stats")}</summary>
        <div class="stat-list">
          ${i.map(([n,a,d])=>{let o=t[a]??0,h=e[a]??0,u=o+h>0?o/(o+h)*100:50;return l`<div class="stat">
              <span class="v ${o>h?"lead":""}">${f(t[a],d)}</span>
              <span class="label">${this._t(n)}</span>
              <span class="v ${h>o?"lead":""}">${f(e[a],d)}</span>
              <div class="bar" style="--share:${u}%"><i></i><i></i></div>
            </div>`})}
        </div>
      </details>
    `:l``}_schedule(){let t=this._config,e=this._state(t.schedule_entity);if(!e||L.has(e.state)||t.max_schedule===0)return c;let s=this._onlyFavorites(tt(e)).slice(0,t.max_schedule);return l`
      <div class="section-title">${this._t("upcoming")}</div>
      ${s.length?l`<ul class="list">
            ${s.map(i=>l`<li>
                <span class="time">${this._time(i.start)}</span>
                <span class="players"
                  >${i.home.name}${this._star(i.home.favorite)} –
                  ${i.away.name}${this._star(i.away.favorite)}</span
                >
                <span class="small">${i.round??""}</span>
              </li>`)}
          </ul>`:l`<div class="empty small">${this._t("no_schedule")}</div>`}
    `}_results(){let t=this._config,e=this._state(t.results_entity);if(!e||L.has(e.state)||t.max_results===0)return c;let s=this._onlyFavorites(tt(e)).slice(0,t.max_results);return l`
      <div class="section-title">${this._t("results")}</div>
      ${s.length?l`<ul class="list">
            ${s.map(i=>l`<li>
                <span class="players">
                  <span class=${i.winner_side==="home"?"winner":""}
                    >${i.home.name}${this._star(i.home.favorite)}</span
                  >
                  <b class="score">${f(i.home_score)}–${f(i.away_score)}</b>
                  <span class=${i.winner_side==="away"?"winner":""}
                    >${i.away.name}${this._star(i.away.favorite)}</span
                  >
                </span>
                <span class="small">${i.round??""}</span>
              </li>`)}
          </ul>`:l`<div class="empty small">${this._t("no_results")}</div>`}
    `}static{this.styles=j`
    :host {
      --pdc-accent: var(--primary-color, #03a9f4);
      --pdc-live: var(--error-color, #db4437);
      --pdc-win: var(--success-color, #43a047);
      --pdc-muted: var(--secondary-text-color, #727272);
      --pdc-line: color-mix(in srgb, var(--primary-text-color, #000) 10%, transparent);
      --pdc-soft: color-mix(in srgb, var(--primary-text-color, #000) 5%, transparent);
      --pdc-fav: var(--warning-color, #ffa600);
      --pdc-gold: #f5b301;
      --pdc-radius: 14px;
    }
    ha-card {
      padding: 16px;
      container-type: inline-size;
      overflow: hidden;
    }
    .header {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      margin-bottom: 12px;
    }
    .title {
      display: flex;
      align-items: center;
      gap: 10px;
      font-size: 1.2em;
      font-weight: 600;
      letter-spacing: -0.01em;
    }
    .logo {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      width: 34px;
      height: 34px;
      border-radius: 10px;
      color: #fff;
      background: linear-gradient(135deg, #e53935, #8e24aa);
      box-shadow: 0 4px 12px color-mix(in srgb, #e53935 35%, transparent);
      --mdc-icon-size: 20px;
    }
    .live-badge {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 4px 10px;
      border-radius: 999px;
      color: var(--pdc-live);
      background: color-mix(in srgb, var(--pdc-live) 14%, transparent);
      font-weight: 700;
      font-size: 0.75em;
      text-transform: uppercase;
      letter-spacing: 0.08em;
    }
    .dot {
      width: 7px;
      height: 7px;
      border-radius: 50%;
      background: var(--pdc-live);
      box-shadow: 0 0 0 0 color-mix(in srgb, var(--pdc-live) 60%, transparent);
      animation: pulse 1.6s infinite;
    }
    @keyframes pulse {
      70% {
        box-shadow: 0 0 0 7px transparent;
      }
      100% {
        box-shadow: 0 0 0 0 transparent;
      }
    }
    @media (prefers-reduced-motion: reduce) {
      .dot {
        animation: none;
      }
    }
    .notice {
      border-radius: 10px;
      padding: 8px 12px;
      margin: 8px 0;
      font-size: 0.88em;
    }
    .notice.warning {
      background: color-mix(in srgb, var(--warning-color, #ffa600) 16%, transparent);
      border-left: 3px solid var(--warning-color, #ffa600);
    }
    .notice.error {
      background: color-mix(in srgb, var(--error-color, #db4437) 16%, transparent);
      border-left: 3px solid var(--error-color, #db4437);
    }
    .match {
      position: relative;
      border-radius: var(--pdc-radius);
      padding: 12px;
      margin: 12px 0;
      background: linear-gradient(
        160deg,
        color-mix(in srgb, var(--pdc-accent) 9%, transparent),
        var(--pdc-soft) 60%
      );
      border: 1px solid var(--pdc-line);
    }
    .match.favorite {
      border-color: color-mix(in srgb, var(--pdc-fav) 70%, transparent);
      background: linear-gradient(
        160deg,
        color-mix(in srgb, var(--pdc-fav) 14%, transparent),
        var(--pdc-soft) 60%
      );
    }
    .fav {
      color: var(--pdc-fav);
      margin-left: 4px;
      font-size: 0.9em;
    }
    .meta {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 6px;
      color: var(--pdc-muted);
      font-size: 0.78em;
      margin-bottom: 10px;
    }
    .competition {
      color: var(--primary-text-color);
      font-weight: 600;
      font-size: 1.1em;
      margin-right: 2px;
    }
    .tag {
      padding: 2px 8px;
      border-radius: 999px;
      background: color-mix(in srgb, var(--pdc-accent) 16%, transparent);
      color: var(--pdc-accent);
      font-weight: 600;
    }
    .tag.ghost {
      background: var(--pdc-soft);
      color: var(--pdc-muted);
    }
    .board {
      display: flex;
      flex-direction: column;
      gap: 6px;
      --cols: 44px 1fr 52px 56px;
    }
    .board.sets {
      --cols: 44px 1fr 48px 48px 56px;
    }
    .row {
      display: grid;
      grid-template-columns: var(--cols);
      align-items: center;
      column-gap: 10px;
    }
    .board.sets .head-row,
    .board.legs .head-row {
      padding: 0 8px;
    }
    .head {
      font-size: 0.68em;
      font-weight: 600;
      color: var(--pdc-muted);
      text-align: center;
      text-transform: uppercase;
      letter-spacing: 0.08em;
    }
    .player-row {
      padding: 8px;
      border-radius: 12px;
      background: var(--card-background-color, var(--ha-card-background, #fff));
      box-shadow: 0 1px 2px rgba(0, 0, 0, 0.06);
      border-left: 3px solid transparent;
      transition:
        border-color 0.3s,
        background 0.3s;
    }
    .player-row.throwing {
      border-left-color: var(--pdc-accent);
      background: color-mix(
        in srgb,
        var(--pdc-accent) 8%,
        var(--card-background-color, var(--ha-card-background, #fff))
      );
    }
    .player-row.won {
      border-left-color: var(--pdc-win);
    }
    .player-row.lost {
      opacity: 0.7;
    }
    .avatar {
      width: 44px;
      height: 44px;
      border-radius: 50%;
      overflow: hidden;
      background: linear-gradient(135deg, var(--pdc-soft), var(--pdc-line));
      display: flex;
      align-items: center;
      justify-content: center;
      font-weight: 700;
      color: var(--pdc-muted);
      box-shadow: 0 0 0 2px var(--card-background-color, #fff), 0 0 0 3px var(--pdc-line);
    }
    .throwing .avatar {
      box-shadow:
        0 0 0 2px var(--card-background-color, #fff),
        0 0 0 4px var(--pdc-accent);
    }
    .avatar img {
      width: 100%;
      height: 100%;
      object-fit: cover;
      object-position: top;
    }
    .name {
      display: flex;
      flex-direction: column;
      min-width: 0;
      gap: 2px;
    }
    .player {
      font-weight: 600;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .player.winner,
    .winner {
      color: var(--pdc-win);
      font-weight: 700;
    }
    .throw {
      color: var(--pdc-accent);
      font-size: 0.7em;
      margin-left: 6px;
      vertical-align: middle;
      animation: blink 1.4s ease-in-out infinite;
    }
    @keyframes blink {
      50% {
        opacity: 0.35;
      }
    }
    @media (prefers-reduced-motion: reduce) {
      .throw {
        animation: none;
      }
    }
    .detail {
      color: var(--pdc-muted);
      font-size: 0.78em;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .num {
      display: flex;
      justify-content: center;
      font-variant-numeric: tabular-nums;
      font-size: 1.05em;
      font-weight: 600;
    }
    .num.big span {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-width: 40px;
      height: 40px;
      padding: 0 4px;
      box-sizing: border-box;
      border-radius: 10px;
      font-size: 1.45em;
      font-weight: 800;
      background: var(--primary-text-color, #212121);
      color: var(--card-background-color, #fff);
    }
    .won .num.big span {
      background: var(--pdc-win);
      color: #fff;
    }
    .num.remaining span {
      padding: 3px 8px;
      border-radius: 8px;
      color: var(--pdc-accent);
      background: color-mix(in srgb, var(--pdc-accent) 14%, transparent);
      font-weight: 700;
    }
    .sub {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      color: var(--pdc-muted);
      font-size: 0.78em;
      margin-top: 8px;
      padding: 0 4px;
    }
    .progress {
      font-weight: 600;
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
      margin-top: 10px;
      font-size: 0.82em;
      border-radius: 10px;
      overflow: hidden;
      background: var(--pdc-soft);
    }
    .setboard th {
      color: var(--pdc-muted);
      font-weight: 600;
      font-size: 0.85em;
      text-transform: uppercase;
      letter-spacing: 0.05em;
    }
    .setboard td,
    .setboard th {
      text-align: center;
      padding: 4px 6px;
    }
    .setboard tr + tr td {
      border-top: 1px solid var(--pdc-line);
    }
    .setboard td.who {
      text-align: left;
      max-width: 10em;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .setboard td.won {
      font-weight: 800;
      color: var(--pdc-win);
    }
    .visits {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin-top: 10px;
    }
    .chip {
      font-size: 0.78em;
      font-weight: 600;
      padding: 3px 10px;
      border-radius: 999px;
      background: var(--card-background-color, #fff);
      border: 1px solid var(--pdc-line);
      font-variant-numeric: tabular-nums;
    }
    .chip.home {
      border-bottom: 2px solid var(--pdc-accent);
    }
    .chip.away {
      border-bottom: 2px solid var(--pdc-muted);
    }
    .chip.max {
      border-color: transparent;
      background: linear-gradient(135deg, var(--pdc-gold), #e53935);
      color: #fff;
      box-shadow: 0 2px 8px color-mix(in srgb, #e53935 40%, transparent);
    }
    .chip.checkout {
      border-color: transparent;
      background: var(--pdc-win);
      color: #fff;
    }
    .stats {
      margin-top: 10px;
    }
    .stats summary {
      cursor: pointer;
      color: var(--pdc-muted);
      font-size: 0.72em;
      font-weight: 600;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      margin-bottom: 6px;
    }
    .stat-list {
      display: flex;
      flex-direction: column;
      gap: 8px;
    }
    .stat {
      display: grid;
      grid-template-columns: 4em 1fr 4em;
      align-items: center;
      row-gap: 3px;
      font-variant-numeric: tabular-nums;
    }
    .stat .v {
      font-weight: 600;
      color: var(--pdc-muted);
    }
    .stat .v:last-of-type {
      text-align: right;
    }
    .stat .v.lead {
      color: var(--primary-text-color);
      font-weight: 800;
    }
    .stat .label {
      text-align: center;
      color: var(--pdc-muted);
      font-size: 0.8em;
    }
    .bar {
      grid-column: 1 / -1;
      display: flex;
      gap: 3px;
      height: 5px;
    }
    .bar i {
      border-radius: 999px;
    }
    .bar i:first-child {
      flex: 0 0 calc(var(--share) - 1.5px);
      background: var(--pdc-accent);
    }
    .bar i:last-child {
      flex: 1;
      background: color-mix(in srgb, var(--pdc-muted) 45%, transparent);
    }
    .section-title {
      margin: 18px 0 6px;
      font-weight: 700;
      color: var(--pdc-muted);
      text-transform: uppercase;
      font-size: 0.72em;
      letter-spacing: 0.1em;
    }
    .list {
      list-style: none;
      margin: 0;
      padding: 0;
      display: flex;
      flex-direction: column;
      gap: 4px;
    }
    .list li {
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 8px 10px;
      border-radius: 10px;
      background: var(--pdc-soft);
    }
    .time {
      font-variant-numeric: tabular-nums;
      font-weight: 700;
      font-size: 0.85em;
      color: var(--pdc-accent);
      background: color-mix(in srgb, var(--pdc-accent) 14%, transparent);
      padding: 2px 8px;
      border-radius: 8px;
      min-width: 3.2em;
      text-align: center;
    }
    .players {
      flex: 1;
      min-width: 0;
    }
    .score {
      display: inline-block;
      margin: 0 6px;
      padding: 1px 8px;
      border-radius: 8px;
      font-variant-numeric: tabular-nums;
      font-weight: 800;
      background: var(--primary-text-color, #212121);
      color: var(--card-background-color, #fff);
    }
    .small {
      font-size: 0.78em;
      color: var(--pdc-muted);
    }
    .empty {
      color: var(--pdc-muted);
      padding: 14px;
      text-align: center;
      border-radius: 10px;
      background: var(--pdc-soft);
    }
    .empty.small {
      padding: 8px 10px;
      text-align: left;
    }
    @container (max-width: 360px) {
      .board {
        --cols: 34px 1fr 40px 46px;
      }
      .board.sets {
        --cols: 34px 1fr 36px 36px 46px;
      }
      .row {
        column-gap: 6px;
      }
      .avatar {
        width: 34px;
        height: 34px;
      }
      .num.big span {
        min-width: 32px;
        height: 32px;
        font-size: 1.2em;
      }
      .list li {
        flex-wrap: wrap;
      }
    }
  `}};customElements.get("pdc-darts-card")||(customElements.define("pdc-darts-card",et),console.info(`%c PDC-DARTS-CARD %c v${Ht} `,"background:#c62828;color:#fff",""));window.customCards=window.customCards??[];window.customCards.some(r=>r.type==="pdc-darts-card")||window.customCards.push({type:"pdc-darts-card",name:"PDC Darts card",description:"Live PDC darts scores, statistics, schedule and results.",preview:!0});export{et as PdcDartsCard};
