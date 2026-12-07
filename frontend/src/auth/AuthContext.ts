import { createContext } from "react";
import type { User } from "../lib/api";

export type AuthValue = {
  user: User | null;
  token: string | null;
  sessionExpired: boolean;
  login: (email: string, password: string) => Promise<void>;
  logout: () => void;
  clearSessionMessage: () => void;
};

export const AuthContext = createContext<AuthValue | undefined>(undefined);
