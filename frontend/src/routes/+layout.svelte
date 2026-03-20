<script lang="ts">
    import { onMount } from 'svelte';
    import { goto } from '$app/navigation';
    import { getMe, logout } from '$lib/api';
    import { currentUser, authLoaded } from '$lib/auth';

    let { children } = $props();

    let user = $state<import('$lib/types').User | null>(null);

    onMount(async () => {
        const me = await getMe();
        if (!me.error) {
            currentUser.set(me as import('$lib/types').User);
        }
        authLoaded.set(true);
    });

    currentUser.subscribe((v) => {
        user = v;
    });

    async function handleLogout() {
        await logout();
        currentUser.set(null);
        goto('/auth');
    }
</script>

<nav>
    <a href="/" class="brand">LifeInvader</a>

    <div class="nav-links">
        <a href="/">Feed</a>

        {#if user}
            {#if user.is_admin}
                <a href="/admin">Admin</a>
            {/if}
            <a href="/me">@{user.username}</a>
            <button class="logout-btn" onclick={handleLogout}>Logout</button>
        {:else}
            <a href="/auth">Login</a>
        {/if}
    </div>
</nav>

<main class="container">
    {@render children()}
</main>

<footer>
    <p>Real Life Invader © 2026</p>
</footer>

<style>
    :global(*, *::before, *::after) {
        box-sizing: border-box;
        margin: 0;
        padding: 0;
    }

    :global(body) {
        font-family: monospace;
        background: #f5f5f5;
        color: #111;
        font-size: 14px;
        line-height: 1.6;
    }

    :global(a) {
        color: #111;
        text-decoration: none;
    }

    :global(a:hover) {
        text-decoration: underline;
    }

    :global(input, textarea, button, select) {
        font-family: monospace;
        font-size: 14px;
    }

    :global(input, textarea) {
        width: 100%;
        padding: 0.4rem 0.6rem;
        border: 1px solid #bbb;
        background: #fff;
        color: #111;
    }

    :global(input:focus, textarea:focus) {
        outline: 2px solid #111;
        outline-offset: -1px;
    }

    :global(button) {
        padding: 0.4rem 1rem;
        border: 1px solid #111;
        background: #111;
        color: #fff;
        cursor: pointer;
    }

    :global(button:hover) {
        background: #333;
    }

    :global(button.secondary) {
        background: #fff;
        color: #111;
    }

    :global(button.secondary:hover) {
        background: #eee;
    }

    :global(.error) {
        color: #c00;
        font-size: 0.85rem;
    }

    nav {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 0.75rem 1.5rem;
        background: #111;
        color: #fff;
        border-bottom: 2px solid #333;
    }

    .brand {
        color: #fff;
        font-weight: bold;
        font-size: 1rem;
        letter-spacing: 0.05em;
        text-transform: uppercase;
    }

    .brand:hover {
        text-decoration: none;
        color: #ccc;
    }

    .nav-links {
        display: flex;
        align-items: center;
        gap: 1.25rem;
    }

    .nav-links a {
        color: #ccc;
    }

    .nav-links a:hover {
        color: #fff;
        text-decoration: none;
    }

    .logout-btn {
        padding: 0.25rem 0.75rem;
        border: 1px solid #555;
        background: transparent;
        color: #ccc;
        cursor: pointer;
        font-size: 13px;
    }

    .logout-btn:hover {
        border-color: #ccc;
        color: #fff;
        background: transparent;
    }

    .container {
        max-width: 760px;
        margin: 2rem auto;
        padding: 0 1rem;
    }

    footer {
        text-align: center;
        padding: 1.5rem;
        border-top: 1px solid #ccc;
        margin-top: 3rem;
        color: #777;
        font-size: 12px;
    }
</style>