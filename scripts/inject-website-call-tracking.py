#!/usr/bin/env python3
"""Google Ads website call tracking (Google forwarding number) on every page. Idempotent.

Visitors who come from a Google ad see a Google forwarding number that rings
through to +49 176 39188235. Google then logs the call (time, length,
answered or missed) under the "Call from website" conversion. Everyone else
keeps seeing +49 176 39188235.

The callback swaps the number in tel: links, in visible text, and in the two
CSS labels that show the number (the ticker and the sticky call bar).
"""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARK = "FgL9CJ2g8KQdEKX3-_1E"
ANCHORS = ["gtag('config', 'AW-18517785509');\n</script>", "gtag('config', 'AW-18517785509');\n\n</script>"]

SNIPPET = r"""
<script>
(function(){
  var OLD_TXT='+49 176 39188235', OLD_TEL='+4917639188235';
  function swap(fmt, tel){
    tel=(tel||fmt).replace(/[^\d+]/g,'');
    document.querySelectorAll('a[href^="tel:"]').forEach(function(a){
      if(a.getAttribute('href').replace(/[^\d+]/g,'')===OLD_TEL){a.setAttribute('href','tel:'+tel);}
    });
    var w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT,null),n;
    while((n=w.nextNode())){if(n.nodeValue.indexOf(OLD_TXT)>-1){n.nodeValue=n.nodeValue.split(OLD_TXT).join(fmt);}}
    var css='';
    ['.site-header','.sticky-call'].forEach(function(sel){
      var el=document.querySelector(sel); if(!el)return;
      var c=getComputedStyle(el,'::before').content;
      if(c&&c.indexOf(OLD_TXT)>-1){css+=sel+'::before{content:'+c.split(OLD_TXT).join(fmt)+' !important}';}
    });
    if(css){var s=document.createElement('style');s.textContent=css;document.head.appendChild(s);}
  }
  gtag('config', 'AW-18517785509/FgL9CJ2g8KQdEKX3-_1E', {
    'phone_conversion_number': '+49 176 39188235',
    'phone_conversion_callback': function(formatted, mobile){
      if(!formatted)return;
      if(document.readyState==='loading'){document.addEventListener('DOMContentLoaded',function(){swap(formatted,mobile);});}
      else{swap(formatted,mobile);}
    }
  });
})();
</script>"""


def main():
    changed = skipped = missing = 0
    for dp, _, files in os.walk(ROOT):
        if "/.git" in dp or "/_build" in dp:
            continue
        for f in files:
            if not f.endswith(".html"):
                continue
            p = os.path.join(dp, f)
            t = open(p, encoding="utf-8").read()
            if MARK in t:
                skipped += 1
                continue
            a = next((x for x in ANCHORS if x in t), None)
            if a is None:
                missing += 1
                continue
            t = t.replace(a, a + SNIPPET, 1)
            open(p, "w", encoding="utf-8").write(t)
            changed += 1
    print("changed", changed, "already", skipped, "no tag (redirect stubs)", missing)


if __name__ == "__main__":
    main()
