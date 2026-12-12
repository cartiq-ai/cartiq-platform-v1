/// <reference types="astro/client" />

interface User {
  id: number;
  email: string;
  name: string;
  is_active: boolean;
  created_at: string;
}

declare namespace App {
  interface Locals {
    user?: User;
    token?: string;
  }
}
