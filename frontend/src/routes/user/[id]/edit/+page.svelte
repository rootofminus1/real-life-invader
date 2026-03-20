<script lang="ts">
    import { onMount } from 'svelte';
    import { page } from '$app/state';
    import { getUser, updateUser, uploadFile, avatarUrl } from '$lib/api';
    import type { User } from '$lib/types';

    let user = $state<User | null>(null);
    let bio = $state('');
    let custom_css = $state('');
    let profile_pic = $state('');
    let file = $state<File | null>(null);
    let saving = $state(false);
    let uploading = $state(false);
    let message = $state('');
    let notFound = $state(false);

    const userId = page.params.id as string;

    onMount(async () => {
        const res = await getUser(userId);
        if (res.error) {
            notFound = true;
            return;
        }
        user = res as User;
        bio = res.bio ?? '';
        custom_css = res.custom_css ?? '';
        profile_pic = res.profile_pic ?? '';
    });

    async function handleUpload() {
        if (!file) return;
        uploading = true;
        try {
            const data = await uploadFile(file);
            profile_pic = data.filename;
        } finally {
            uploading = false;
        }
    }

    async function save() {
        saving = true;
        message = '';
        try {
            const res = await updateUser(userId, { bio, custom_css, profile_pic });
            if (res.error) {
                message = res.error;
            } else {
                message = 'Saved.';
            }
        } finally {
            saving = false;
        }
    }
</script>

{#if notFound}
    <p>User not found.</p>
{:else if user}
    <h1>Edit @{user.username}</h1>

    <div class="edit">
        <div class="avatar-section">
            <img class="avatar" src={avatarUrl(profile_pic)} alt="preview" />
            <div class="upload-row">
                <input
                    type="file"
                    accept="image/*"
                    onchange={(e) => {
                        const t = e.target as HTMLInputElement;
                        file = t.files?.[0] ?? null;
                    }}
                />
                <button onclick={handleUpload} disabled={!file || uploading} class="secondary">
                    {uploading ? 'Uploading...' : 'Upload'}
                </button>
            </div>
            <label>
                Profile pic filename
                <input bind:value={profile_pic} placeholder="e.g. avatar.jpg" />
            </label>
        </div>

        <label>
            Bio
            <textarea bind:value={bio} placeholder="Bio" rows="4"></textarea>
        </label>

        <label>
            Custom CSS
            <textarea bind:value={custom_css} placeholder="Custom CSS" rows="4"></textarea>
        </label>

        {#if message}
            <p class={message === 'Saved.' ? 'ok' : 'error'}>{message}</p>
        {/if}

        <div class="actions">
            <button onclick={save} disabled={saving}>
                {saving ? 'Saving...' : 'Save'}
            </button>
            <a href={`/user/${userId}`}><button class="secondary">Cancel</button></a>
        </div>
    </div>
{:else}
    <p>Loading...</p>
{/if}

<style>
    h1 {
        font-size: 1.25rem;
        font-weight: bold;
        margin-bottom: 1.5rem;
        border-bottom: 2px solid #111;
        padding-bottom: 0.5rem;
        text-transform: uppercase;
    }

    .edit {
        display: flex;
        flex-direction: column;
        gap: 1rem;
        max-width: 480px;
    }

    .avatar-section {
        display: flex;
        flex-direction: column;
        gap: 0.5rem;
        align-items: flex-start;
    }

    .avatar {
        width: 80px;
        height: 80px;
        border-radius: 50%;
        object-fit: cover;
        border: 1px solid #ccc;
    }

    .upload-row {
        display: flex;
        gap: 0.5rem;
        align-items: center;
        width: 100%;
    }

    .upload-row input[type='file'] {
        flex: 1;
        border: none;
        padding: 0;
        background: none;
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

    label input,
    label textarea {
        font-size: 14px;
        color: #111;
    }

    .actions {
        display: flex;
        gap: 0.5rem;
    }

    .ok {
        color: #060;
        font-size: 0.85rem;
    }
</style>