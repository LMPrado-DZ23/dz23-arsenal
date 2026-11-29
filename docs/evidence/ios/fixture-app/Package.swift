// swift-tools-version:6.2
// Fixture de homologação: app iOS mínimo usado para provar que a toolchain Linux constrói um
// pacote cujo alvo é iOS. Não é produto; serve para medir.
import PackageDescription

let package = Package(
    name: "Dz23FixtureApp",
    platforms: [.iOS(.v17)],
    targets: [
        .executableTarget(
            name: "Dz23FixtureApp",
            path: "Sources/Dz23FixtureApp"
        )
    ]
)
