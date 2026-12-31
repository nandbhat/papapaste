import CryptoKit
import Foundation

let args = CommandLine.arguments
let key = try Curve25519.Signing.PublicKey(rawRepresentation: Data(base64Encoded: args[1])!)
let archive = try Data(contentsOf: URL(fileURLWithPath: args[3]), options: .mappedIfSafe)
guard let signature = Data(base64Encoded: args[2]), key.isValidSignature(signature, for: archive) else {
    fatalError("Update signature does not match the public key shipped with PapaPaste")
}
