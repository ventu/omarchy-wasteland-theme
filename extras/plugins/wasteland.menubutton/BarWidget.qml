import QtQuick
import Quickshell
import Quickshell.Io
import qs.Ui

// Omarchy's menu button (same clicks as omarchy.menu's bar widget: left opens
// the Omarchy menu, right opens a terminal). While the Wasteland theme's
// status strip is on (STATUS_STRIP in themes/wasteland/extras/features.conf,
// via wasteland-extras.json) it shows the radiation trefoil instead of the
// Omarchy logo. The menu itself is still omarchy.menu.
BarWidget {
  id: root
  moduleName: "wasteland.menubutton"

  property bool extrasStatusStrip: false
  // Zone aura (extras/auras.conf): a trefoil in that aura's accent colour,
  // assets/trefoil-<name>.svg (made by tools/make-zone-wallpapers.py).
  property string auraName: ""
  readonly property string assetsDir: Quickshell.env("HOME") + "/.config/omarchy/themes/wasteland/extras/assets/"
  readonly property string trefoilPath: root.assetsDir + (root.auraName ? "trefoil-" + root.auraName + ".svg" : "trefoil-accent.svg")

  function applyExtras(text) {
    try {
      var state = JSON.parse(String(text || "{}"))
      root.extrasStatusStrip = state.statusStrip === true
      var name = state.aura ? String(state.aura.name || "") : ""
      root.auraName = /^[a-z0-9-]+$/.test(name) ? name : ""
    } catch (e) {
      root.extrasStatusStrip = false
      root.auraName = ""
    }
  }

  FileView {
    path: Quickshell.env("HOME") + "/.local/state/omarchy/wasteland-extras.json"
    watchChanges: true
    printErrors: false
    onFileChanged: reload()
    onLoaded: root.applyExtras(text())
    onLoadFailed: root.applyExtras("")
  }

  Component {
    id: trefoilIcon
    // Fixed size: the icon loader has none of its own and scales the
    // painted bounds to the bar's icon size.
    Image {
      width: 16
      height: 16
      source: "file://" + root.trefoilPath
      sourceSize.width: 64
      sourceSize.height: 64
      fillMode: Image.PreserveAspectFit
      smooth: true
    }
  }

  implicitWidth: button.implicitWidth
  implicitHeight: button.implicitHeight

  BarIconButton {
    id: button
    anchors.fill: parent
    bar: root.bar
    text: root.extrasStatusStrip ? "" : "\ue900"
    fontFamily: "omarchy"
    iconComponent: root.extrasStatusStrip ? trefoilIcon : null
    onPressed: function(button) {
      if (!root.bar) return
      if (button === Qt.RightButton) root.bar.run("xdg-terminal-exec")
      else root.bar.run("omarchy-shell shell toggle omarchy.menu '{\"menu\":\"root\"}'")
    }
  }
}
