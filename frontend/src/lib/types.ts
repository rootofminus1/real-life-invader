export type User = {
    id: number;
    username: string;
    password_hash?: string;
    bio: string;
    custom_css: string;
    profile_pic: string;
    is_admin: number;
    created_at: string;
};

export type Post = {
    id: number;
    content: string;
    created_at: string;
    user_id: number;
    username: string;
    profile_pic: string;
};

export type Log = {
    id: number;
    ip: string;
    user_id?: number;
    action?: string;
    details?: string;
    created_at: string;
};