<script lang="ts">
    import { onMount } from 'svelte';
    import { goto } from '$app/navigation';
    import { currentUser, authLoaded } from '$lib/auth';
    import { avatarUrl } from '$lib/api';
    import type { User } from '$lib/types';

    const BASE = 'http://localhost:8000';

    
    let user = $state<User | null>(null);
    let loaded = $state(false);
    let deleting = $state(false);

    onMount(() => {
        const unsub = authLoaded.subscribe((ready) => {
            if (!ready) return;
            loaded = true;
            const unsub2 = currentUser.subscribe((v) => {
                user = v;
                if (!v) goto('/auth');
            });
            return unsub2;
        });
        return unsub;
    });

    async function deleteAccount() {
        if (!confirm('Delete your account? This cannot be undone.')) return;
        deleting = true;
        const res = await fetch(`${BASE}/users/me/delete`, {
            method: 'POST',
            credentials: 'include',
        });
        const data = await res.json();
        if (data.status === 'deleted') {
            currentUser.set(null);
            goto('/auth');
        }
        deleting = false;
    }
</script>

{#if !loaded}
    <p class="muted">Loading...</p>
{:else if user}
    <div class="profile">
        <img class="avatar" src={avatarUrl(user.profile_pic)} alt={user.username} />

        <h2>{user.username}</h2>

        {#if user.is_admin}
            <span class="badge">admin</span>
        {/if}

        <div class="bio">{@html user.bio}</div>

        <div class="actions">
            <a href="/me/edit"><button>Edit Profile</button></a>
            <button class="danger" onclick={deleteAccount} disabled={deleting}>
                {deleting ? 'Deleting...' : 'Delete Account'}
            </button>
        </div>
    </div>

    {@html `<style>${user.custom_css}</style>`}
{/if}

<style>
    .profile {
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 0.75rem;
        padding-top: 1rem;
    }

    .avatar {
        width: 90px;
        height: 90px;
        border-radius: 50%;
        object-fit: cover;
        border: 1px solid #ccc;
    }

    h2 { font-size: 1.1rem; font-weight: bold; }

    .badge {
        background: #111;
        color: #fff;
        font-size: 11px;
        padding: 0.1rem 0.5rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
    }

    .bio {
        max-width: 480px;
        text-align: center;
        color: #333;
    }

    .actions {
        display: flex;
        gap: 0.5rem;
        margin-top: 0.5rem;
        align-items: center;
    }

    .danger {
        background: #fff;
        color: #c00;
        border-color: #c00;
    }

    .danger:hover {
        background: #c00;
        color: #fff;
    }

    .muted { color: #777; }
</style>