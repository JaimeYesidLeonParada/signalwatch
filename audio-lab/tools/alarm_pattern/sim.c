#include "alarm_pattern.h"
#include <stdio.h>
#include <string.h>
int main(int c,char**v){ tone_spectrum_init(); 
 for(int a=1;a<c;a++){ FILE*f=fopen(v[a],"rb"); if(!f) return 1; static alarm_pattern_t p; alarm_pattern_init(&p); int16_t s[512]; tone_frame_t t; long n=0,last=-9999; int ep=0;
  char*b=strrchr(v[a],'/'); printf("%-24s",b?b+1:v[a]); int tones=0;
  while(fread(s,2,512,f)==512){ tone_spectrum_analyze(s,&t); tones+=t.tone>=0; if(alarm_pattern_add(&p,&t)){ if(n-last>310){ep++; printf(" %.1fs@%d",(n+1)*.032,TONE_BIN_HZ(t.tone<0?0:t.tone));} last=n;} n++; }
  printf("  | %d episodios, %.1f min, tramos con tono %.0f%%\n",ep,n*.032/60,100.*tones/n); fclose(f);} }
