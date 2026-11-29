// hello.swift — fonte mínimo para provar compilação iOS em macOS na nuvem.
//
// Por que não o app SwiftUI inteiro: este arquivo tem de compilar com `swiftc` puro, sem projeto Xcode
// e sem SwiftPM, para que a prova rode em qualquer runner macOS com Xcode instalado. UIKit garante que
// o binário dependa da SDK do iOS (e não só do host).
import UIKit

final class Prova: NSObject {
    func ola() -> String {
        let versao = UIDevice.current.systemVersion
        return "dz23 ios proof ok (\(versao))"
    }
}

print(Prova().ola())
