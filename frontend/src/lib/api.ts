import type { User, Post, Log } from './types';

const BASE = 'http://localhost:8000';

const opts = {
    credentials: 'include' as RequestCredentials,
};



export async function login(username: string, password: string): Promise<User & { error?: string }> {
    const res = await fetch(`${BASE}/login`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password }),
        ...opts,
    });
    return res.json();
}

export async function logout(): Promise<void> {
    await fetch(`${BASE}/logout`, { method: 'POST', ...opts });
}

export async function register(username: string, password: string): Promise<{ status?: string; error?: string }> {
    const res = await fetch(`${BASE}/register`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password }),
        ...opts,
    });
    return res.json();
}


export async function getMe(): Promise<User & { error?: string }> {
    const res = await fetch(`${BASE}/users/me`, opts);
    return res.json();
}

export async function updateMe(data: Partial<User>): Promise<{ status?: string; error?: string }> {
    const res = await fetch(`${BASE}/users/me/edit`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data),
        ...opts,
    });
    return res.json();
}

export async function deleteMe(): Promise<{ status?: string; error?: string }> {
    const res = await fetch(`${BASE}/users/me/delete`, {
        method: 'POST',
        ...opts,
    });
    return res.json();
}


export async function getUser(id: string): Promise<User & { error?: string }> {
    const res = await fetch(`${BASE}/users/${id}`, opts);
    return res.json();
}

export async function getUsers(): Promise<Pick<User, 'id' | 'username' | 'profile_pic' | 'is_admin'>[]> {
    const res = await fetch(`${BASE}/users`, opts);
    return res.json();
}

export async function updateUser(id: string, data: Partial<User>): Promise<{ status?: string; error?: string }> {
    const res = await fetch(`${BASE}/users/${id}/edit`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data),
        ...opts,
    });
    return res.json();
}



export async function getPosts(): Promise<Post[]> {
    const res = await fetch(`${BASE}/posts`, opts);
    return res.json();
}

export async function createPost(content: string): Promise<{ status?: string; error?: string }> {
    const res = await fetch(`${BASE}/posts`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ content }),
        ...opts,
    });
    return res.json();
}



export async function getLogs(): Promise<Log[]> {
    const res = await fetch(`${BASE}/logs`, opts);
    return res.json();
}

export async function deleteLogs(): Promise<{ status?: string }> {
    const res = await fetch(`${BASE}/logs`, { method: 'DELETE', ...opts });
    return res.json();
}



export async function uploadFile(file: File): Promise<{ filename: string }> {
    const form = new FormData();
    form.append('file', file);
    const res = await fetch(`${BASE}/upload`, {
        method: 'POST',
        body: form,
        ...opts,
    });
    return res.json();
}

export function avatarUrl(filename: string | undefined | null): string {
    if (!filename) return `${BASE}/uploads/default.png`;
    return `${BASE}/uploads/${filename}`;
}