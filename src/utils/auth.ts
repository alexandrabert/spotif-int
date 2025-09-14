import crypto from "crypto";
import { SECRET_PASSWORD } from "../data/data";
// Hash du mot de passe pour accéder à la page secrète
// Pré-calculé pour garantir la cohérence entre client et serveur
export const SECRET_HASH = generatePasswordHash(SECRET_PASSWORD);

// Fonction pour générer le hash SHA256 d'un mot de passe
export function generatePasswordHash(password: string): string {
  return crypto.createHash("sha256").update(password).digest("hex");
}

// Fonction pour vérifier si un hash correspond à un mot de passe
export function verifyPassword(password: string, hash: string): boolean {
  return generatePasswordHash(password) === hash;
}

// Fonction pour vérifier l'accès à la page secrète
export function hasSecretAccess(hash: string): boolean {
  return hash === SECRET_HASH;
}
