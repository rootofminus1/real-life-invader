<script lang="ts">
    import { onMount } from 'svelte';
    import { goto } from '$app/navigation';
    import { getLogs, deleteLogs, getUsers, avatarUrl } from '$lib/api';
    import { currentUser, authLoaded } from '$lib/auth';
    import type { Log, User } from '$lib/types';

    let logs = $state<Log[]>([]);
    let users = $state<Pick<User, 'id' | 'username' | 'profile_pic' | 'is_admin'>[]>([]);
    let loaded = $state(false);
    let notAdmin = $state(false);
    let clearing = $state(false);

    onMount(() => {
        const unsub = authLoaded.subscribe((ready) => {
            if (!ready) return;
            loaded = true;
            const unsub2 = currentUser.subscribe(async (v) => {
                if (!v) { goto('/auth'); return; }
                if (!v.is_admin) {
                    notAdmin = true;
                    return;
                }
                notAdmin = false;
                [logs, users] = await Promise.all([getLogs(), getUsers()]);
            });
            return unsub2;
        });
        return unsub;
    });

    async function clearLogs() {
        if (!confirm('Delete all logs?')) return;
        clearing = true;
        await deleteLogs();
        logs = [];
        clearing = false;
    }
</script>

{#if !loaded}
    <p class="muted">Loading...</p>
{:else if notAdmin}
    <p class="error">Access denied.</p>
{:else}
    <div class="header-row">
        <h1>Admin Panel</h1>
        <button class="danger small" onclick={clearLogs} disabled={clearing || logs.length === 0}>
            {clearing ? 'Clearing...' : 'Clear Logs'}
        </button>
    </div>

    <div class="admin">
        <!-- LEFT: logs -->
        <div class="logs">
            <h2>Logs {#if logs.length > 0}<span class="count">({logs.length})</span>{/if}</h2>

            {#if logs.length === 0}
                <p class="muted">No logs.</p>
            {:else}
                {#each logs as log}
                    <div class="log">
                        <div class="log-meta">
                            <span class="action">{log.action ?? '—'}</span>
                            <span class="muted">uid:{log.user_id ?? 'anon'}</span>
                            <span class="muted">{log.ip}</span>
                            <span class="muted">{new Date(log.created_at).toLocaleString()}</span>
                        </div>
                        <p class="details">{@html log.details}</p>
                    </div>
                {/each}
            {/if}
        </div>

        <div class="user-panel">
            <h2>Users ({users.length})</h2>
            <div class="user-list">
                {#each users as u}
                    <a href={`/user/${u.id}`} class="user-row">
                        <img
                            class="avatar"
                            src={avatarUrl(u.profile_pic)}
                            alt={u.username}
                        />
                        <span class="uname">{u.username}</span>
                        {#if u.is_admin}
                            <span class="badge">admin</span>
                        {/if}
                    </a>
                {/each}
            </div>
        </div>
    </div>
{/if}

<style>
    .header-row {
        display: flex;
        align-items: baseline;
        justify-content: space-between;
        margin-bottom: 1.5rem;
        border-bottom: 2px solid #111;
        padding-bottom: 0.5rem;
    }

    h1 {
        font-size: 1.25rem;
        font-weight: bold;
        text-transform: uppercase;
    }

    h2 {
        font-size: 0.85rem;
        font-weight: bold;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 0.75rem;
        color: #555;
    }

    .count { font-weight: normal; color: #888; }

    .admin {
        display: grid;
        grid-template-columns: 1fr 200px;
        gap: 2rem;
        align-items: start;
    }

    .logs { display: flex; flex-direction: column; }

    .log {
        border-top: 1px solid #e8e8e8;
        padding: 0.5rem 0;
    }

    .log-meta {
        display: flex;
        gap: 0.6rem;
        flex-wrap: wrap;
        align-items: baseline;
        margin-bottom: 0.15rem;
    }

    .action { font-weight: bold; font-size: 13px; }
    .details { font-size: 12px; color: #555; word-break: break-all; }

    /* USERS */
    .user-panel {
        border-left: 1px solid #ddd;
        padding-left: 1.25rem;
    }

    .user-list {
        display: flex;
        flex-direction: column;
        gap: 0;
    }

    .user-row {
        display: flex;
        align-items: center;
        gap: 0.6rem;
        padding: 0.4rem 0.3rem;
        border-radius: 3px;
        text-decoration: none;
        color: #111;
        border-bottom: 1px solid #eee;
    }

    .user-row:hover {
        background: #f0f0f0;
        text-decoration: none;
    }

    .avatar {
        width: 28px;
        height: 28px;
        border-radius: 50%;
        object-fit: cover;
        border: 1px solid #ddd;
        flex-shrink: 0;
    }

    .uname {
        font-size: 13px;
        flex: 1;
        min-width: 0;
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
    }

    .badge {
        background: #111;
        color: #fff;
        font-size: 9px;
        padding: 0.1rem 0.35rem;
        text-transform: uppercase;
        letter-spacing: 0.07em;
        flex-shrink: 0;
    }

    .muted { color: #888; font-size: 12px; }

    .small { font-size: 12px; padding: 0.25rem 0.7rem; }

    .danger {
        background: #fff;
        color: #c00;
        border-color: #c00;
    }

    .danger:hover:not(:disabled) {
        background: #c00;
        color: #fff;
    }

    .danger:disabled {
        opacity: 0.4;
        cursor: default;
    }
</style>