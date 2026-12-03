#!/usr/bin/env python3
"""Generator for the somacomarchy-plugins fleet diagrams.

One fleet map + one mini wire-in per fleet plugin. LCARS roles only,
gold on at most 2 elements per diagram, 4px grid, mono type.
Run: python3 build_diagrams.py   (writes the SVGs beside this file)
"""
import math, os

OUT = os.path.dirname(os.path.abspath(__file__))

PAPER = "#08090A"; PANEL = "#101214"; INK = "#E8E6E1"; MUTED = "#9A978E"
SOFT = "#565A60"; RULE = "#2A2D31"; GOLD = "#C9A227"
FONT = "ui-monospace, 'IBM Plex Mono', Menlo, Consolas, monospace"

def esc(s):
    return s.replace("&", "&#38;").replace("<", "&#60;").replace(">", "&#62;")

class Svg:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.parts = []
        self.gold = 0
    def add(self, s): self.parts.append(s)
    def rect(self, x, y, w, h, fill=PANEL, stroke=RULE, sw=1, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')
    def line(self, x1, y1, x2, y2, stroke=SOFT, sw=1, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{sw}"{d}/>')
    def arrow(self, x1, y1, x2, y2, stroke=SOFT, sw=1, dash=None):
        self.line(x1, y1, x2, y2, stroke, sw, dash)
        ang = math.atan2(y2 - y1, x2 - x1)
        for da in (2.75, -2.75):
            hx = x2 + 9 * math.cos(ang + da); hy = y2 + 9 * math.sin(ang + da)
            self.line(x2, y2, hx, hy, stroke, sw)
    def text(self, x, y, s, size=14, fill=INK, anchor="start", weight=None,
             ls=None, style=""):
        w = f' font-weight="{weight}"' if weight else ""
        l = f' letter-spacing="{ls}"' if ls else ""
        self.add(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" '
                 f'text-anchor="{anchor}"{w}{l} {style}>{esc(s)}</text>')
    def hex(self, cx, cy, s, fill=PANEL, stroke=INK, sw=2, dash=None, gold=False):
        if gold: self.gold += 1
        pts = []
        for i in range(6):
            a = math.radians(60 * i)
            pts.append(f"{cx + s * math.cos(a):.0f},{cy + s * math.sin(a) * 0.88:.0f}")
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<polygon points="{" ".join(pts)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')
    def chip(self, x, y, w, h, name, role=None, stroke=RULE, name_fill=INK):
        self.rect(x, y, w, h)
        if role:
            self.text(x + 16, y + 22, name, 15, name_fill, weight="bold")
            self.text(x + 16, y + 40, role, 12, MUTED)
        else:
            self.text(x + 16, y + h / 2 + 5, name, 14, name_fill, weight="bold")
    def save(self, name):
        body = "\n".join(self.parts)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
               f'width="{self.w}" height="{self.h}" font-family="{FONT}">\n'
               f'<rect x="0" y="0" width="{self.w}" height="{self.h}" fill="{PAPER}"/>\n'
               f'{body}\n</svg>\n')
        path = os.path.join(OUT, name)
        with open(path, "w") as f: f.write(svg)
        print(f"{name}: {self.w}x{self.h}, {len(svg)} B, gold elements: {self.gold}")
        assert self.gold <= 2, f"gold law broken in {name}"

def header(g, eyebrow, title, state):
    g.text(40, 48, eyebrow, 13, MUTED, ls="3")
    g.text(40, 92, title, 30, INK, weight="bold")
    g.text(40, 120, state, 14, MUTED)

def wire(name, eyebrow, title, state, hexlabel, hexsub, bins, calls,
         writes, update, hexdash=None, goldhex=False, callnote=None,
         underlabel="THE PANEL"):
    """Shared wire-in layout: hex | caller bins | calls; writes + update band."""
    g = Svg(1240, 724)
    header(g, eyebrow, title, state)
    # subject hex
    g.hex(156, 332, 92, stroke=GOLD if goldhex else INK, dash=hexdash, gold=goldhex)
    g.text(156, 338, hexlabel, 17, INK, anchor="middle", weight="bold")
    g.text(156, 444, hexsub, 11, MUTED, anchor="middle")
    g.text(156, 476, underlabel, 11, SOFT, anchor="middle", ls="2")
    # bins column
    g.text(296, 176, "CALLER BINS · THE PANEL'S OWN VERBS", 12, MUTED, ls="2")
    y = 190
    for bn, br in bins:
        g.chip(296, y, 360, 52, bn, br)
        y += 60
    g.arrow(252, 332, 292, 332, INK)
    # calls column
    g.text(736, 176, "CALLS", 12, MUTED, ls="2")
    y = 190
    for cn, cd in calls:
        g.chip(736, y, 464, 52, cn, cd)
        y += 60
    g.arrow(660, 332, 732, 332, INK)
    if callnote:
        words, lines, cur = callnote.split(), [], ""
        for wd in words:
            if len(cur) + len(wd) + 1 > 62:
                lines.append(cur); cur = wd
            else:
                cur = (cur + " " + wd).strip()
        if cur: lines.append(cur)
        for ln in lines:
            g.text(736, y + 10, ln, 12, SOFT)
            y += 18
    # bottom band: writes + update
    g.line(40, 560, 1200, 560, RULE)
    g.text(40, 592, "WRITES", 12, MUTED, ls="2")
    x = 40
    for wtxt in writes:
        wdt = 24 + len(wtxt) * 8
        g.rect(x, 608, wdt, 36, PANEL, GOLD if wtxt.startswith("*") else RULE)
        if wtxt.startswith("*"): g.gold += 1
        g.text(x + 12, 631, wtxt.lstrip("*"), 13, INK)
        x += wdt + 12
    g.text(40, 684, "UPDATE", 12, MUTED, ls="2")
    g.text(120, 684, update, 13, INK)
    g.save(name)

# ---------------------------------------------------------------- fleet map
def fleet_map():
    g = Svg(1400, 984)
    header(g, "WIRE-IN · THE FLEET AT A GLANCE", "One serve, every surface, one memory",
           "The harness the fleet pages document: plugins call the serve, records land in the store, identity outlives the box.")
    # super repo index (top left) and Imbue (top right)
    g.chip(40, 148, 320, 56, "SOMACOMARCHY-PLUGINS", "this repo · fleet.json + README, no code")
    g.chip(1040, 148, 320, 56, "IMBUE", "summons · state back · receipts return")
    # manager hex under the index
    g.hex(200, 316, 64)
    g.text(200, 312, "MANAGER", 13, INK, anchor="middle", weight="bold")
    g.text(200, 332, "the fleet panel", 10, MUTED, anchor="middle")
    g.arrow(200, 208, 200, 248, INK)
    g.text(212, 232, "reads fleet.json", 11, SOFT)
    # serve core
    g.hex(700, 428, 100, sw=3)
    g.text(700, 420, "TESSERAX", 20, INK, anchor="middle", weight="bold")
    g.text(700, 444, "the serve · loopback", 11, MUTED, anchor="middle")
    # surface hexes
    surf = [
        (700, 224, "TESSERA", "the seat", None),
        (420, 316, "CONVERSATION", "chat panel", None),
        (980, 316, "FORMA", "geometry", None),
        (420, 548, "REMOVE YOUR DATA", "cases, on-box", None),
    ]
    for cx, cy, nm, sub, dash in surf:
        g.hex(cx, cy, 64, dash=dash)
        if nm == "REMOVE YOUR DATA":
            g.text(cx, cy - 10, "REMOVE", 13, INK, anchor="middle", weight="bold")
            g.text(cx, cy + 8, "YOUR DATA", 13, INK, anchor="middle", weight="bold")
            g.text(cx, cy + 26, sub, 10, MUTED, anchor="middle")
        else:
            g.text(cx, cy - 2, nm, 12 if len(nm) > 12 else 13, INK, anchor="middle", weight="bold")
            g.text(cx, cy + 16, sub, 10, MUTED, anchor="middle")
    for (x1, y1, x2, y2) in [(700, 292, 700, 324), (488, 340, 596, 396),
                            (912, 340, 804, 396), (488, 524, 624, 488)]:
        g.arrow(x1, y1, x2, y2, SOFT)
    g.text(716, 316, "every surface calls the serve", 11, SOFT)
    g.arrow(268, 316, 356, 316, SOFT)
    g.arrow(1040, 428, 1052, 428, SOFT, dash="6 4")
    g.line(1052, 428, 1052, 204, SOFT, dash="6 4")
    g.text(1064, 340, "summon route (design)", 11, SOFT)
    # seat + theme boxes (not chat surfaces)
    g.chip(1080, 600, 280, 52, "IMBUE SEAT", "package route · seats the app")
    g.rect(1080, 664, 280, 52, PANEL, RULE, dash="6 4")
    g.text(1096, 686, "IMBUE THEME", 15, INK, weight="bold")
    g.text(1096, 704, "design · nothing to install yet", 12, MUTED)
    # memory store band (gold element 1: the store outline)
    g.rect(240, 716, 920, 84, PANEL, GOLD, 2); g.gold += 1
    g.text(264, 748, "IMBUUID-MEM · THE APPEND-ONLY STORE", 14, INK, weight="bold")
    g.text(264, 772, "every record carries its surface · pulls are exact sets", 12, MUTED)
    x = 764
    for k in ["conversation", "panel", "note", "capture"]:
        wdt = 28 + len(k) * 8
        g.rect(x, 736, wdt, 36); g.text(x + 12, 759, k, 12, INK)
        x += wdt + 12
    for (x1, y1, x2) in [(420, 616, 420), (980, 384, 980)]:
        g.arrow(x1, y1, x2, 712, SOFT)
    g.text(452, 668, "records land here", 11, SOFT)
    # identity repo band; gold element 2: the chain arrow out of the store
    g.arrow(700, 804, 700, 848, GOLD, 3); g.gold += 1
    g.rect(240, 852, 920, 72, PANEL, RULE)
    g.text(264, 884, "IDENTITY REPO · SoMaCoSF/muse-identity", 14, INK, weight="bold")
    g.text(264, 908, "per-agent identity + mailboxes · git is the transport · agents outlive any one machine", 12, MUTED)
    g.text(40, 960, "Solid = built or device-proven · dashed = design or specified · gold = the record, and where it goes next", 12, SOFT)
    g.save("fleet-map.svg")

# ---------------------------------------------------------------- wire-ins
def main():
    fleet_map()

    wire("wire-tessera.svg", "WIRE-IN · SOMACOMARCHY.TESSERA",
         "Tessera: the seat the fleet talks through",
         "Repo serves 0.11.0 · 0.12.0 is a local tranche · DEVICE-PROVEN on the founder's box",
         "TESSERA", "somacomarchy.tessera",
         [("tessera-serve", "runs the tesserax server on loopback"),
          ("tessera-probe", "serve state as one JSON object"),
          ("tessera-ask", "the chat call, in the caller layer"),
          ("tessera-update-check", "the 11016 check verb (0.12.0 tranche)"),
          ("infomarchy-open", "launches the wallpaper layer, verified live"),
          ("tessera-mem", "bridge to the shared memory log")],
         [("tesserax (upstream binary)", "POST /v1/chat/completions · never modified"),
          ("the fleet's panels", "every chat surface calls this endpoint"),
          ("omarchy-shell", "plugin install + enable · station IPC")],
         ["shared memory log records", "billing traces (0.12.0)"],
         "bin/plugin-update against its own repo · states current / available / ahead / unknown",
         callnote="Panel seats today: Server · Updates · Station · Machine · Infomarchy · MCP · Memory · Conversation (groups; tab form is its named conformance step)")

    wire("wire-conversation.svg", "WIRE-IN · SOMACOMARCHY.CONVERSATION",
         "Conversation: the standalone chat panel",
         "Local build 0.3.0 · repo serves 0.1.0 · BUILT (device-proven first run at 0.1.0)",
         "CONVERSATION", "somacomarchy.conversation",
         [("conversation-ask", "thread-aware ask: context, then the call"),
          ("conversation-probe", "serve + panel state as JSON"),
          ("conversation-capture", "screenshots via the Omasnap route"),
          ("conversation-update-check", "the 11016 check verb"),
          ("conversation-state", "settings, persisted by the panel"),
          ("conversation-docs", "the Docs seat's shipped texts")],
         [("the Tessera serve", "streaming chat completions · one non-streaming retry"),
          ("imbuuid-mem verbs", "mem-context runs before each ask"),
          ("Omasnap / grim", "the capture stack's own screenshot route")],
         ["*conversation records · surface = conversation", "capture records · kind capture"],
         "bin/conversation-update applies the 11016 flow against its own repo · ahead is a fact, never an offer",
         goldhex=True,
         callnote="Tabs: Chat · Capture · State · Docs · two doors: bar widget + IPC target somacomarchy.conversation")

    wire("wire-memory.svg", "WIRE-IN · SOMACOMARCHY.IMBUUID-MEM",
         "Memory: the store every surface writes to",
         "Local build 0.2.0 · repo serves 0.1.0 · BUILT · the provenance workbench (SOM-DOC-11037)",
         "MEMORY", "somacomarchy.imbuuid-mem",
         [("mem-add", "the only writer · append-only by API shape"),
          ("mem-context / mem-search / mem-tail", "reads the surfaces call before an ask"),
          ("mem-pull / mem-replay", "provops: the exact set · re-derive a thread"),
          ("mem-audit / mem-validate", "provops: integrity · conformance, report only"),
          ("mem-kind", "the kind registry, extended by rows"),
          ("mem-update-check", "the 11016 check verb")],
         [("its own SQLite store", "records + kinds · two tables, no migrations"),
          ("the surfaces (inbound)", "conversation, RYD, forma write through mem-add"),
          ("git (export / import)", "records travel as files when a surface moves")],
         ["*the records themselves · kinds seeded: conversation / spawn / trace / panel / note / capture",
          "provop receipts · kind panel"],
         "bin/mem-update applies the 11016 flow against its own repo · snapshots land in the state dir, never the plugins dir",
         goldhex=True,
         callnote="Tabs: Log · DB View · Provenance · State · Docs · semantic ranking may reorder a governed set; it never widens it")

    wire("wire-forma.svg", "WIRE-IN · SOMACOMARCHY.FORMA",
         "Forma: geometry authoring, receipted runs",
         "Local build 0.3.0 · repo serves 0.2.0 · BUILT · the engine itself is exercised on the box, not on the build VM",
         "FORMA", "somacomarchy.forma",
         [("forma-install", "installs / refreshes the engine at its pin"),
          ("forma-server-ctl", "the engine server's lifecycle"),
          ("forma-run", "evaluate a script · one receipt per run"),
          ("forma-chat", "the chat adapter: closed context list"),
          ("forma-update-check", "the 11016 check verb (plugin, not engine)"),
          ("forma-state", "settings + active tab, persisted")],
         [("the forma engine", "pinned Rust build · GLB out · mesh-grade lane"),
          ("the Tessera serve", "chat via the adapter, proposals tap-gated"),
          ("imbuuid-mem verbs", "run receipts import as records")],
         ["run receipts · runs/<stamp>.receipt.json", "chat thread records · surface = forma"],
         "two updates, kept separate on the panel's face: engine refresh (forma-install) vs plugin update (forma-update)",
         callnote="Tabs: Server · Script · Chat · State · Docs · proposals: pipe-script (edit) · run (act) · geometry (design, never executes)")

    wire("wire-ryd.svg", "WIRE-IN · SOMACOMARCHY.REMOVEYOURDATA",
         "Remove Your Data: the campaign, on the person's own box",
         "v0.5.0 on branch imbuement-first-class · 3 commits local, unpushed · DEVICE-PROVEN (patches 11/17 on the box)",
         "RYD", "somacomarchy.removeyourdata",
         [("ryd-chat", "ask counts-only / drive · proposals validated"),
          ("ryd-install", "engine: reset to pin, re-apply the patch queue"),
          ("ryd-update-check", "the 11016 check verb"),
          ("ryd-ask", "counts-only questions to the serve"),
          ("ryd-docs", "the Docs seat's shipped texts"),
          ("ryd-probe", "engine pin · patch count · serve health")],
         [("the engine (upstream, pinned)", "ryd.py at pin e5d69b2 + the fork patch queue"),
          ("the Tessera serve", "chat completions through ryd-chat only"),
          ("the dashboard", "loopback 127.0.0.1:8765 · origin-gated")],
         ["chat thread · chat-thread.jsonl, mode 0600, surface = ryd", "identity records in the workspace · nothing leaves the machine"],
         "plugin updates ride the branch · engine updates land only via ryd-install (the queue re-applies, or the update is not done)",
         callnote="Tabs: Roster · Cases · Chat · Updates · State · Docs · ask mode never opens the thread file (tested, seeded name)")

    wire("wire-manager.svg", "WIRE-IN · SOMACOMARCHY.MANAGER",
         "Manager: the fleet's own panel",
         "Local build 0.1.1 · repo serves 0.1.0 · BUILT · state computed from bytes, not claims",
         "MANAGER", "somacomarchy.manager",
         [("manager-fetch", "clone / pull this index + every plugin repo"),
          ("manager-install", "verify manifest id · snapshot · copy · enable"),
          ("manager-probe", "row state from bytes: clone vs installed"),
          ("manager-state", "settings, persisted by the panel")],
         [("somacomarchy-plugins (this repo)", "fleet.json, fetched into the state dir"),
          ("each plugin's own repo", "git clone / pull · the install source"),
          ("omarchy-shell", "rescanPlugins + plugin enable")],
         ["no memory records of its own", "snapshots in its state-dir backups/"],
         "itself: a row in its own list · an installed build ahead of its repo is never overwritten",
         callnote="Seats: Fleet source · Plugins · repo:null entries (Seat, Theme) render as info rows with no install control")

    wire("wire-preflight.svg", "WIRE-IN · SOMACOMARCHY.PREFLIGHT",
         "Preflight: the box, graded against the fleet's own records",
         "v0.1.0 · repo serves 0.1.0 · BUILT · the checklist is data, editable from the panel (SOM-DOC-11044)",
         "PREFLIGHT", "somacomarchy.preflight",
         [("preflight-run", "runs exactly the selected checks · read-only"),
          ("preflight-probe", "manifest + selection + last run as JSON"),
          ("preflight-manifest", "add / remove / reset · writes the override"),
          ("preflight-state", "selection + settings, persisted by the panel"),
          ("preflight-update-check", "the 11016 check verb"),
          ("preflight-docs", "the Docs seat's shipped texts")],
         [("checks.json (the seed)", "the checklist as data · the state-dir override outranks it"),
          ("the box itself", "PATH · files · loopback ports · the fleet index on the box"),
          ("the fleet's records", "every item names the record it came from")],
         ["run receipts · kind panel, surface = preflight (via mem-add, when mem is installed)",
          "last-run.json + runs.jsonl in its own state dir"],
         "bin/preflight-update applies the 11016 flow against its own repo · ahead is a fact, never an offer",
         callnote="Tabs: Checks · Results · Manifest · State · Docs · the seed is never rewritten; Reset deletes the override")

    wire("wire-cli.svg", "WIRE-IN · SOMACOMARCHY.CLI",
         "CLI: the somacomarchy command, carried by its panel",
         "v0.2.0 · repo serves 0.2.0 · BUILT · the TUI release: somacomarchy-tui + self-update + fleet install (SOM-DOC-11055)",
         "CLI", "somacomarchy.cli",
         [("somacomarchy", "the command itself · read / act / sensitive classes · --json"),
          ("cli-install", "Install / Repair · --remove restores · backup-first, idempotent"),
          ("cli-probe", "the installed command's state as JSON"),
          ("cli-state", "ST1-ST5 in the standard shape"),
          ("cli-update-check", "the 11016 check verb · the clone grades, the fetch advises"),
          ("cli-update", "applies the 11016 flow against its own repo")],
         [("~/.local/bin", "where the command and its fleet.json land"),
          ("its own repo", "the update check's fresh clone"),
          ("the command's state dir", "invocations.jsonl, append-only")],
         ["invocation receipts · the command's own invocations.jsonl",
          "verdicts.jsonl in ~/.local/state/omarchy/cli-panel"],
         "bin/cli-update applies the 11016 flow · after a plugin update, one Install / Repair tap brings the installed command current",
         callnote="Tabs: Status · State · Docs · no chat surface registered: the command's agent face lives in the CLI itself")

    wire("wire-container.svg", "WIRE-IN · SOMACOMARCHY.CONTAINER",
         "Container: the one panel container",
         "v0.1.0 · repo serves 0.1.0 · BUILT (SOM-DOC-11056)",
         "CONTAINER", "somacomarchy.container",
         [("container-admit", "admission + close · mints the session UUID"),
          ("container-state", "settings · the display act · the session read"),
          ("container-probe", "discovery + instances as one JSON object"),
          ("container-capture", "the Omasnap route, delegated (CT8)"),
          ("container-artifacts", "the artifact door (CT29-32)"),
          ("container-receipt", "receipts for non-state acts")],
         [("chat-surface.json registrations", "discovery over the installed plugins dir"),
          ("the surfaces' Content.qml", "instantiated by Loader in the container window (OPEN-6)"),
          ("bin/conversation-ask", "the box's source channel, in the conversation tree")],
         ["records.jsonl · every receipt carries its sessionUuid",
          "instances.json · the switcher's truth"],
         "bin/container-update applies the 11016 flow against its own repo",
         callnote="Header: switcher · panel id · session UUID · Capture / Detach / Duplicate / Close · Keys popup (global map + the displayed panel's declared keys)")

    wire("wire-seat.svg", "WIRE-IN · SOMACOMARCHY.IMBUE-SEAT",
         "Imbue Seat: the app, seated on stock Omarchy",
         "v1.0.0 · package route, no plugin repo · BUILT · device proof (Wayland seat) still owed",
         "SEAT", "somacomarchy.imbue-seat",
         [("install-seat.sh", "the package installer (the route in)"),
          ("imbue-seat-launch", "binary resolution · seat guard · summon mode"),
          ("uninstall-seat.sh", "removes the seat, backups stay")],
         [("the Imbue binary", "debug build artifact, 480 MB · ARTIFACT.json is its record"),
          ("Hyprland / the shell", "the seat the app opens on")],
         ["journal lines on failure · no memory records yet"],
         "package route: re-run install-seat.sh with a newer package · there is no repo to check against",
         callnote="Not a plugin add: the seat is a package. The founder's ruling (SOM-DOC-11010): seat on stock, the fork stays fallback",
         underlabel="THE PACKAGE")

    wire("wire-theme.svg", "WIRE-IN · SOMACOMARCHY.IMBUE-THEME",
         "Imbue Theme: the look, with Infomarchy as the wallpaper",
         "DESIGN · theme payload + design record only · nothing to install yet",
         "THEME", "somacomarchy.imbue-theme",
         [("theme/imbue/colors.toml", "the payload: Imbue palette v1, dark matte"),
          ("omarchy-theme-set imbue", "the stock activation route (designed)"),
          ("somacomarchy.imbue-theme", "the bridge plugin · DESIGN ONLY")],
         [("Infomarchy", "already the wallpaper layer (WlrLayer.Background)"),
          ("Station (third party)", "a truce is requested, never written")],
         ["nothing yet · the spawn contract's receipts are designed, not built"],
         "none yet · the panel standard binds this plugin at build time",
         hexdash="6 4",
         callnote="Spawn contract (designed): typed request, validate, execute, verify, exactly one receipt",
         underlabel="THE DESIGN")

if __name__ == "__main__":
    main()
