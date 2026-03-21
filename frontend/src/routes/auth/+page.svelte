<script lang="ts">
    import { tick } from 'svelte';
    import { goto } from '$app/navigation';
    import { login, register } from '$lib/api';
    import { currentUser } from '$lib/auth';

    let mode = $state<'login' | 'register'>('login');
    let username = $state('');
    let password = $state('');
    let error = $state('');
    let loading = $state(false);

    function isStrongPassword(pw: string) {
        return /^(?=.*[A-Za-z])(?=.*\d)[A-Za-z\d]{8,}$/.test(pw);
    }

    async function submit() {
        error = '';
        if (mode === 'register' && !isStrongPassword(password)) {
            error = 'Password must be ≥8 chars, include letters and numbers';
            return;
        }
        
        loading = true;
        try {
            if (mode === 'login') {
                const res = await login(username, password);
                if (res.error) {
                    error = res.error;
                } else {
                    currentUser.set(res);
                    await tick();
                    goto('/', { replaceState: true });
                }
            } else {
                const res = await register(username, password);
                if (res.error) {
                    error = res.error;
                } else {
                    // auto-login after register
                    const res2 = await login(username, password);
                    if (!res2.error) {
                        currentUser.set(res2);
                    }
                    await tick();
                    goto('/', { replaceState: true });
                }
            }
        } catch (e) {
            error = 'Something went wrong.';
        } finally {
            loading = false;
        }
    }
</script>

<div class="auth-wrap">
    <h1>{mode === 'login' ? 'Login' : 'Register'}</h1>

    <div class="form">
        <label>
            Username
            <input bind:value={username} placeholder="username" autocomplete="username" />
        </label>

        <label>
            Password
            <input type="password" bind:value={password} placeholder="password" autocomplete="current-password" />
        </label>

        {#if error}
            <p class="error">{error}</p>
        {/if}

        <button onclick={submit} disabled={loading || !username || !password}>
            {loading ? '...' : mode === 'login' ? 'Login' : 'Register'}
        </button>

        <button
            class="secondary"
            onclick={() => { mode = mode === 'login' ? 'register' : 'login'; error = ''; }}
        >
            Switch to {mode === 'login' ? 'register' : 'login'}
        </button>
    </div>
</div>

<style>
    .auth-wrap {
        max-width: 360px;
        margin: 3rem auto;
    }

    h1 {
        font-size: 1.25rem;
        font-weight: bold;
        margin-bottom: 1.5rem;
        border-bottom: 2px solid #111;
        padding-bottom: 0.5rem;
        text-transform: uppercase;
    }

    .form {
        display: flex;
        flex-direction: column;
        gap: 0.75rem;
    }

    label {
        display: flex;
        flex-direction: column;
        gap: 0.25rem;
        font-size: 12px;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #555;
    }

    label input {
        color: #111;
        font-size: 14px;
    }
</style>