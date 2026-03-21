<script lang="ts">
    import { onMount } from 'svelte';
    import { page } from '$app/state';
    import { getUser, avatarUrl } from '$lib/api';
    import type { User } from '$lib/types';
    import { currentUser } from '$lib/auth';

    let user = $state<User | null>(null);
    let notFound = $state(false);

    onMount(async () => {
        const res = await getUser(page.params.id as string);
        if (res.error) {
            notFound = true;
        } else {
            user = res as User;
        }
    });
</script>

{#if notFound}
    <p>User not found.</p>
{:else if user}
    <div class="profile">
        <img class="avatar" src={avatarUrl(user.profile_pic)} alt={user.username} />

        <h2>{user.username}</h2>

        {#if user.is_admin}
            <span class="badge">admin</span>
        {/if}

        <div class="bio">{user.bio}</div>
        

        <div class="actions">
            {#if $currentUser && ($currentUser.id === user.id || $currentUser.is_admin)}
                <a href={`/user/${user.id}/edit`}>
                    <button class="secondary">Edit Profile</button>
                </a>
            {/if}
            <!-- <a href={`/user/${user.id}/edit`}><button class="secondary">Edit Profile</button></a> -->
        </div>
    </div>

    {@html `<style>${user.custom_css}</style>`}
{:else}
    <p class="muted">Loading...</p>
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

    .actions { margin-top: 0.5rem; }
    .muted { color: #777; }
</style>