// App.swift — app iOS mínimo (UIKit) para produzir um .app de verdade no runner macOS.
//
// Compilado com `-parse-as-library` porque `@main` num arquivo sem top-level code precisa disso.
// Não usa SwiftUI de propósito: menos dependência, build mais rápido e determinístico no CI.
import UIKit

@main
final class AppDelegate: UIResponder, UIApplicationDelegate {
    var window: UIWindow?

    func application(
        _ application: UIApplication,
        didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]?
    ) -> Bool {
        let janela = UIWindow(frame: UIScreen.main.bounds)
        let tela = UIViewController()
        tela.view.backgroundColor = .systemBackground

        let rotulo = UILabel()
        rotulo.text = "dz23 ios proof"
        rotulo.accessibilityIdentifier = "dz23-proof-label"
        rotulo.translatesAutoresizingMaskIntoConstraints = false
        tela.view.addSubview(rotulo)
        NSLayoutConstraint.activate([
            rotulo.centerXAnchor.constraint(equalTo: tela.view.centerXAnchor),
            rotulo.centerYAnchor.constraint(equalTo: tela.view.centerYAnchor),
        ])

        janela.rootViewController = tela
        janela.makeKeyAndVisible()
        window = janela
        return true
    }
}
