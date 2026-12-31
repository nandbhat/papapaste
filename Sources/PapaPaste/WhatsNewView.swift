import SwiftUI

struct ReleaseNotes: Decodable {
    let version: String
    let beta: Int
    let changes: [String]

    static func load(from bundle: Bundle = .main) -> [ReleaseNotes] {
        guard let url = bundle.url(forResource: "Changes", withExtension: "json"),
              let data = try? Data(contentsOf: url) else { return [] }
        return (try? JSONDecoder().decode([Self].self, from: data)) ?? []
    }
}

struct WhatsNewView: View {
    let releases: [ReleaseNotes]
    let close: () -> Void

    var body: some View {
        VStack(spacing: 0) {
            ScrollView {
                VStack(alignment: .leading, spacing: 18) {
                    if releases.isEmpty {
                        Text("Release notes are unavailable in this copy of PapaPaste.")
                    }
                    ForEach(releases.indices, id: \.self) { index in
                        let release = releases[index]
                        if index > 0 { Divider() }
                        HStack(alignment: .firstTextBaseline) {
                            Text("Beta \(release.beta)")
                                .font(.title3.bold())
                            Text(verbatim: release.version)
                                .foregroundStyle(.secondary)
                                .font(.callout)
                        }
                        .accessibilityElement(children: .combine)
                        .accessibilityAddTraits(.isHeader)
                        VStack(alignment: .leading, spacing: 10) {
                            ForEach(release.changes.indices, id: \.self) { line in
                                HStack(alignment: .firstTextBaseline, spacing: 9) {
                                    Text("•").foregroundStyle(.secondary).accessibilityHidden(true)
                                    Text(verbatim: release.changes[line])
                                        .fixedSize(horizontal: false, vertical: true)
                                }
                            }
                        }
                    }
                }
                .frame(maxWidth: .infinity, alignment: .leading)
                .padding(24)
                .textSelection(.enabled)
            }
            Divider()
            HStack {
                Spacer()
                Button("Done", action: close).keyboardShortcut(.defaultAction)
            }.padding(14)
        }
        .frame(width: 480, height: 456)
        .onExitCommand(perform: close)
    }
}
