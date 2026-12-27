import AppKit
import ClipboardCore
import SwiftUI

enum StackAction {
    case deliver(PasteStack.Delivery)
    case move(UUID, Int)
    case skip, undo, cancel, toggleDetails
}

final class StackPanel: NSPanel {
    override var canBecomeKey: Bool { false }
    override var canBecomeMain: Bool { false }

    init() {
        super.init(contentRect: NSRect(origin: .zero, size: PanelLayout.stackSize(count: 0, expanded: false)),
                   styleMask: [.borderless, .nonactivatingPanel], backing: .buffered, defer: false)
        level = .floating
        collectionBehavior = [.canJoinAllSpaces, .fullScreenAuxiliary, .transient]
        hidesOnDeactivate = false
        isMovableByWindowBackground = true
        isOpaque = false
        backgroundColor = .clear
        hasShadow = true
        title = "PapaPaste Paste Stack"
    }

    func update(_ stack: PasteStack, automatic: Bool, expanded: Bool, perform: @escaping (StackAction) -> Void) {
        guard stack.active else {
            orderOut(nil)
            contentView = nil
            return
        }
        let size = PanelLayout.stackSize(count: stack.entries.count, expanded: expanded)
        if frame.size != size {
            // Keep the trailing edge still when the user opens or closes the list.
            let origin = NSPoint(x: frame.maxX - size.width, y: frame.maxY - size.height)
            setFrame(NSRect(origin: origin, size: size), display: false)
        }
        if isVisible, let screen {
            setFrame(constrainFrameRect(frame, to: screen), display: false)
        }
        if !isVisible, let screen = NSScreen.screens.first(where: { $0.frame.contains(NSEvent.mouseLocation) })
            ?? NSScreen.main {
            setFrameTopLeftPoint(NSPoint(x: screen.visibleFrame.maxX - frame.width - 16,
                                         y: screen.visibleFrame.maxY - 16))
        }
        let view = StackView(stack: stack, automatic: automatic, expanded: expanded, perform: perform)
        if let host = contentView as? NSHostingView<StackView> {
            host.rootView = view
        } else {
            let host = NSHostingView(rootView: view)
            host.sizingOptions = []
            contentView = host
        }
        orderFrontRegardless()
    }
}

private struct StackView: View {
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    let stack: PasteStack
    let automatic: Bool
    let expanded: Bool
    let perform: (StackAction) -> Void

    var body: some View {
        if expanded && stack.next != nil {
            details
        } else {
            indicator
        }
    }

    private var disclosure: some View {
        let label = expanded ? "Hide stack details" : "Show stack details"
        return Button { perform(.toggleDetails) } label: {
            Image(systemName: expanded ? "chevron.up" : "chevron.down")
                .font(.system(size: 11, weight: .semibold))
                .frame(width: 22, height: 24)
                .contentShape(Rectangle())
        }
        .buttonStyle(.plain).accessibilityLabel(label).help(label)
    }

    private var cancel: some View {
        Button { perform(.cancel) } label: {
            Image(systemName: "xmark.circle.fill")
                .foregroundStyle(.secondary)
                .frame(width: 20, height: 24)
                .contentShape(Rectangle())
        }
        .buttonStyle(.plain).help("Cancel stack (⇧⌘C)").accessibilityLabel("Cancel stack")
    }

    private var indicator: some View {
        let count = stack.entries.count
        return HStack(spacing: 6) {
            Image(systemName: "square.stack").foregroundStyle(.secondary).accessibilityHidden(true)
            if count == 0 {
                Text("Copy to start a stack")
                Spacer(minLength: 0)
            } else {
                Text(count == 1 ? "1 clip ready" : "\(count) clips ready")
                    .fontWeight(.medium).monospacedDigit()
                Spacer(minLength: 0)
                if automatic {
                    Text("⌘V to paste next").foregroundStyle(.secondary)
                } else {
                    Button("Copy Next") { perform(.deliver(.next)) }
                        .controlSize(.small)
                        .help("Copy the next clip, then press ⌘V to paste")
                }
                disclosure
            }
            cancel
        }
        .font(.system(size: 12))
        .lineLimit(1)
        .padding(.horizontal, 12)
        .frame(maxWidth: .infinity, maxHeight: .infinity)
        .background(.regularMaterial, in: Capsule())
    }

    private var details: some View {
        VStack(alignment: .leading, spacing: 9) {
            HStack {
                Label(stack.collecting ? "Collecting copies" : "Paste Stack", systemImage: "square.stack")
                    .font(.headline)
                Spacer()
                Text("\(stack.entries.count) left").monospacedDigit().foregroundStyle(.secondary)
                    .contentTransition(reduceMotion ? .identity : .numericText())
                    .animation(reduceMotion ? nil : .easeOut(duration: 0.12), value: stack.entries.count)
                disclosure
                cancel
            }
            ScrollViewReader { proxy in
                rows
                    .onChange(of: stack.entries.first?.id) { next in
                        if let next { proxy.scrollTo(next, anchor: .top) }
                    }
            }
            HStack {
                Button { perform(.undo) } label: { Label("Undo", systemImage: "arrow.uturn.backward") }
                    .disabled(!stack.canUndo)
                    .help("Restore the last stack change only")
                Button("Skip") { perform(.skip) }.help("Remove the next item")
                Spacer()
                Button(automatic ? "Paste All" : "Copy All") { perform(.deliver(.remaining)) }
                    .disabled(!stack.canCombine)
                    .help(stack.canCombine ? "Combine all remaining items in order" : "Paste images or mixed types one at a time")
            }
            .controlSize(.small)
            Divider()
            HStack {
                Text(!stack.canCombine && stack.entries.count > 1
                     ? (automatic ? "One at a time · ⌘V" : "Copy one at a time, then ⌘V")
                     : (automatic ? "⌘V to paste next" : "Copy an item, then press ⌘V"))
                    .font(.caption).foregroundStyle(.secondary)
                Spacer()
                Button(automatic ? "Paste Next" : "Copy Next") { perform(.deliver(.next)) }
                    .buttonStyle(.borderedProminent)
            }
        }
        .padding(14)
        .frame(maxWidth: .infinity, maxHeight: .infinity)
        .background(.regularMaterial, in: RoundedRectangle(cornerRadius: 16))
    }

    private var rows: some View {
        let entries = stack.entries
        return List {
            ForEach(Array(entries.enumerated()), id: \.element.id) { index, entry in
                HStack(spacing: 7) {
                    Image(systemName: "line.3.horizontal").foregroundStyle(.secondary)
                    Text(index == 0 ? "Next" : String(index + 1))
                        .font(.caption.bold().monospacedDigit())
                        .foregroundStyle(index == 0 ? Color.accentColor : .secondary)
                        .frame(width: 32)
                    if let image = entry.content.image, let cg = image.thumbnail(maxPixels: 64) {
                        Image(decorative: cg, scale: 1).resizable().scaledToFit().frame(width: 24, height: 22)
                    } else if entry.content.files != nil {
                        Image(systemName: "folder").foregroundStyle(.secondary)
                    }
                    let preview = entry.text.prefix(150).split(whereSeparator: { $0.isWhitespace })
                        .joined(separator: " ")
                    Text(verbatim: preview.isEmpty ? "(Whitespace)" : preview)
                        .lineLimit(1)
                        .frame(maxWidth: .infinity, alignment: .leading)
                        .contentShape(Rectangle())
                        .onTapGesture(count: 2) { perform(.deliver(.row(entry.id))) }
                    Button { perform(.deliver(.row(entry.id))) } label: {
                        Image(systemName: automatic ? "arrow.turn.down.left" : "doc.on.doc")
                    }
                    .buttonStyle(.borderless)
                    .help(automatic ? "Paste this item now" : "Copy this item now")
                    .accessibilityLabel("\(automatic ? "Paste" : "Copy") item \(index + 1)")
                }
                .padding(.vertical, 3)
                .id(entry.id)
                .accessibilityAction(named: automatic ? "Paste now" : "Copy now") { perform(.deliver(.row(entry.id))) }
                .listRowBackground(index == 0 ? Color.accentColor.opacity(0.1) : Color.clear)
            }
            .onMove { offsets, gap in
                guard offsets.count == 1, let source = offsets.first, entries.indices.contains(source) else { return }
                perform(.move(entries[source].id, gap))
            }
        }
        .listStyle(.plain)
        .animation(reduceMotion ? nil : .easeOut(duration: 0.12), value: entries.first?.id)
        .environment(\.defaultMinListRowHeight, 30)
        .scrollContentBackground(.hidden)
        .background(Color(nsColor: .controlBackgroundColor), in: RoundedRectangle(cornerRadius: 9))
    }
}
