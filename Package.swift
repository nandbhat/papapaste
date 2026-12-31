// swift-tools-version: 5.9
import PackageDescription

let package = Package(
    name: "PapaPaste",
    platforms: [.macOS(.v13)],
    targets: [
        .target(name: "ClipboardCore"),
        .binaryTarget(
            name: "Sparkle",
            url: "https://github.com/sparkle-project/Sparkle/releases/download/2.11.2/Sparkle-for-Swift-Package-Manager.zip",
            checksum: "0510ce38ba0f7404ea1898c90eb6126990f995fca74e6d0e6145651e5896fa68"
        ),
        .executableTarget(name: "PapaPaste", dependencies: ["ClipboardCore", "Sparkle"],
                          linkerSettings: [.unsafeFlags(["-Xlinker", "-rpath", "-Xlinker", "@executable_path/../Frameworks"])]),
        .executableTarget(name: "HistoryChecks", dependencies: ["ClipboardCore"], path: "Tests/ClipboardCoreTests")
    ]
)
