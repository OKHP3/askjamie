// Site entry point, not a publisher file. The publisher bundle next to it
// renders every .mermaid element by itself when it loads after the page has
// finished loading, before the caller can configure it. That would bypass the
// lazy queue, theme colors and security settings in assets/js/. Turn that off
// here; a page can still opt in with initialize({ startOnLoad: true }).
import mermaid from "./mermaid-max.esm.min.mjs";

mermaid.startOnLoad = false;

export default mermaid;
