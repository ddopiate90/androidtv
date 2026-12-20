#!/usr/bin/env python3
"""Host unit checks for extracted modified functions; does not build an APK."""
import pathlib, subprocess, sys, tempfile
repo = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else '.')
core = (repo/'src/core/live.c').read_text()
sheet = (repo/'src/screens/streams.c').read_text()
stremio = (repo/'src/core/stremio.c').read_text()
def between(s, a, b):
    start = s.index(a)
    return s[start:s.index(b, start)]
source = r'''
#include <assert.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <pthread.h>
#include <unistd.h>
#define SB_ID 128
#define SB_ADDON_BASE 256
#define SB_ADDON_Q 128
#define MAXG 24
#define STORE_MAX 1000
#define PER_ADDON 150
typedef struct { char id[SB_ID], type[16], name[96], logo[300], poster[300]; } LiveCh;
typedef struct { char id[SB_ID], type[16]; } LiveAlias;
typedef struct { char path[512], q[128]; } CatalogDef;
typedef struct { char url[256], hdrs[256], rhdrs[256], ext[256]; int p2p; } Stream;
typedef struct { char name[96]; Stream *items; int n; } StreamGroup;
static struct { CatalogDef def; LiveCh *ch; int n; } cats[64];
static int ncat;
static unsigned catalogRevision;
static int works(const Stream *s) { if (strstr(s->url, "slow")) usleep(50000); return strstr(s->url, "online") != NULL; }
static int live_type(const char *t) { return !strcmp(t,"tv") || !strcmp(t,"channel"); }
''' + between(core, 'static void name_key(', 'static int has_name(') + between(core, 'int live_check_source(', '/* streams of a channel that failed') + r'''
typedef struct { Stream *items; int n; } Group;
static struct { unsigned tok; int ng, liveChecks, liveDone, loading, open; char type[16]; Group groups[MAXG]; } S;
static void add(const Stream *a, int n, int g, const char *name, int resume) {
    (void)name; (void)resume;
    if (g >= S.ng) S.ng = g+1;
    Group *p = &S.groups[g];
    p->items = realloc(p->items, (p->n + n)*sizeof(Stream));
    assert(p->items);
    memcpy(p->items + p->n, a, n*sizeof(Stream)); p->n+=n;
}
''' + between(sheet, 'typedef struct CheckJob {', 'static void on_any(') + r'''
typedef struct { char base[256], query[128], prefix[64]; int enabled; } cJSON;
static int sb_addon_on(const cJSON *a) { return a->enabled; }
static void addon_base(const cJSON *a,char *s,size_t n){snprintf(s,n,"%s",a->base);}
static void addon_query(const cJSON *a,char *s,size_t n){snprintf(s,n,"%s",a->query);}
static int addon_serves(const cJSON *a,const char *r,const char *t,const char *id){(void)r;(void)t;return a->enabled&&!strncmp(id,a->prefix,strlen(a->prefix));}
''' + between(stremio, '#define LIVE_ROUTES 32', 'int sb_stream_addons(') + r'''
static void fixture(int k, const char *base, const char *q, LiveCh *ch, int n){
    snprintf(cats[k].def.path,sizeof cats[k].def.path,"%s/catalog/tv/test",base);
    snprintf(cats[k].def.q,sizeof cats[k].def.q,"%s",q);
    cats[k].ch=ch; cats[k].n=n;
}
static int count_sources(void){int n=0;for(int i=0;i<S.ng;i++)n+=S.groups[i].n;return n;}
static void wait_drain(void){for(int i=0;i<300&&S.liveChecks;i++){check_drain();usleep(1000);}check_drain();assert(S.liveChecks==0);}
int main(void){
    LiveCh a[]={{"a:espn","tv","ESPN HD","",""},{"a:espn2","tv","ESPN 2","",""},{"a:caze","tv","CazéTV","",""}};
    LiveCh b[]={{"b:sports","tv","ESPN [FHD]","",""},{"b:sports1","tv","ESPN 4K","",""},{"b:espn2","tv","ESPN2","",""},{"b:caze","tv","CAZETV","",""},{"b:news","tv","ESPN News","",""}};
    LiveCh c[]={{"c:sports","tv","ESPN","",""}};
    fixture(0,"https://a.test","",a,3);fixture(1,"https://b.test","p=x",b,5);fixture(2,"https://b.test","p=y",c,1);ncat=3;
    LiveCh out[9]; assert(live_unique_channels(out,9)==4);
    assert(!strcmp(out[0].id,"a:espn"));assert(!strcmp(out[1].id,"a:espn2"));
    LiveAlias routes[LIVE_ROUTES];
    assert(live_aliases("https://b.test","p=x","tv","a:espn",routes,LIVE_ROUTES)==2);
    assert(!strcmp(routes[0].id,"b:sports"));assert(!strcmp(routes[1].id,"b:sports1"));
    assert(live_aliases("https://b.test","p=y","tv","a:espn",routes,LIVE_ROUTES)==1);
    assert(!strcmp(routes[0].id,"c:sports"));
    assert(live_aliases("https://b.test","wrong","tv","a:espn",routes,LIVE_ROUTES)==0);
    assert(live_aliases("https://b.tes","p=x","tv","a:espn",routes,LIVE_ROUTES)==0);
    assert(live_aliases("https://b.test","p=x","tv","a:espn2",routes,LIVE_ROUTES)==1);
    cJSON ad={"https://b.test","p=x","b:",1};
    assert(live_routes(&ad,"tv","a:espn",routes)==2);
    ad.enabled=0;assert(live_routes(&ad,"tv","a:espn",routes)==0);
    Stream x={"https://a.test/online","Authorization: a","","",0}, y=x, z=x;
    strcpy(z.hdrs,"Authorization: b");
    assert(live_same_source(&x,&y));assert(!live_same_source(&x,&z));
    assert(live_check_source(&x));y.p2p=1;assert(!live_check_source(&y));
    strcpy(y.url,"https://a.test/offline");y.p2p=0;assert(!live_check_source(&y));
    strcpy(S.type,"tv"); S.tok=1; S.loading=1; check_reset(S.tok);
    StreamGroup g={.name="test",.n=4,.items=malloc(4*sizeof(Stream))};
    g.items[0]=x;g.items[1]=x;g.items[2]=y;g.items[3]=z;
    on_part(&g,0,(void*)(uintptr_t)S.tok);
    S.liveDone=1;wait_drain();assert(count_sources()==2);assert(!S.loading);
    Stream slow={"https://b.test/slow-online","","","",0};
    S.liveChecks+=check_queue(&slow,1,"old",S.tok);
    check_reset(++S.tok);
    usleep(100000);check_drain();assert(count_sources()==2);
    for(int i=0;i<S.ng;i++)free(S.groups[i].items);
    puts("PASS: canonical channel grouping, addon-specific IDs and query isolation, disabled addons, source deduplication, direct probe filter, asynchronous cancellation.");
    return 0;
}
'''
source = '#include <stdint.h>\n' + source
with tempfile.TemporaryDirectory() as td:
    f=pathlib.Path(td)/'t.c'; f.write_text(source)
    exe=pathlib.Path(td)/'t'
    subprocess.run(['cc','-std=gnu11','-Wall','-Wextra','-pthread',str(f),'-o',str(exe)],check=True)
    subprocess.run([str(exe)],check=True)
