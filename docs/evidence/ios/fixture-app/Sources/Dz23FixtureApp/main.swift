import SwiftUI

@main
struct Dz23FixtureApp: App {
    var body: some Scene {
        WindowGroup {
            VStack(spacing: 12) {
                Text("dz23 fixture")
                    .font(.title)
                Text("app mínimo para homologar a toolchain iOS em Linux")
                    .font(.footnote)
                    .multilineTextAlignment(.center)
            }
            .padding()
        }
    }
}
