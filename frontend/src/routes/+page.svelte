<script lang="ts">
    import { onMount } from 'svelte';
    import { getPosts, createPost, avatarUrl } from '$lib/api';
    import { currentUser } from '$lib/auth';
    import type { Post, User } from '$lib/types';

    let posts = $state<Post[]>([]);
    let loading = $state(true);
    let user = $state<User | null>(null);
    let newContent = $state('');
    let posting = $state(false);
    let postError = $state('');


    currentUser.subscribe((v) => { user = v; });

    onMount(async () => {
        try {
            posts = await getPosts();
        } catch (e) {
            console.error(e);
        } finally {
            loading = false;
        }
    });


    async function submitPost() {
        if (!newContent.trim()) return;
        posting = true;
        postError = '';
        try {
            const res = await createPost(newContent);
            if (res.error) {
                postError = res.error;
            } else {
                newContent = '';
                posts = await getPosts();
            }
        } catch (e) {
            postError = 'Something went wrong.';
        } finally {
            posting = false;
        }
    }

    function renderMarkdown(text: string): string {
        return text.replace(
            /\[([^\]]+)\]\(([^)]+)\)/g,
            '<a href="$2" target="_blank" rel="noopener">$1</a>'
        );
    }
</script>

<h1>Feed</h1>

{#if user}
    <div class="compose">
        <textarea
            bind:value={newContent}
            placeholder="What's on your mind? Markdown links supported: [text](url)"
            rows="3"
        ></textarea>
        {#if postError}
            <p class="error">{postError}</p>
        {/if}
        <div class="compose-actions">
            <button onclick={submitPost} disabled={posting || !newContent.trim()}>
                {posting ? 'Posting...' : 'Post'}
            </button>
        </div>
    </div>
{:else}
    <p class="login-prompt"><a href="/auth">Log in</a> to post.</p>
{/if}

{#if loading}
    <p class="muted">Loading...</p>
{:else if posts.length === 0}
    <p class="muted">No posts yet.</p>
{:else}
    {#each posts as post}
        <div class="post">
            <a href={`/user/${post.user_id}`}>
                <img class="avatar" src={avatarUrl(post.profile_pic)} alt={post.username} />
            </a>
            <div class="post-body">
                <div class="post-meta">
                    <a href={`/user/${post.user_id}`} class="username">{post.username}</a>
                    <span class="timestamp">{new Date(post.created_at).toLocaleString()}</span>
                </div>
                <p class="content">{@html renderMarkdown(post.content)}</p>
            </div>
        </div>
    {/each}
{/if}

<style>
    h1 {
        font-size: 1.25rem;
        font-weight: bold;
        margin-bottom: 1.5rem;
        border-bottom: 2px solid #111;
        padding-bottom: 0.5rem;
    }

    .compose {
        background: #fff;
        border: 1px solid #ccc;
        padding: 1rem;
        margin-bottom: 1.5rem;
    }

    .compose textarea {
        resize: vertical;
        margin-bottom: 0.5rem;
    }

    .compose-actions {
        display: flex;
        justify-content: flex-end;
    }

    .login-prompt {
        color: #555;
        margin-bottom: 1.5rem;
    }

    .muted { color: #777; }

    .post {
        display: flex;
        gap: 0.85rem;
        padding: 0.85rem;
        border: 1px solid #ddd;
        background: #fff;
        margin-bottom: 0.75rem;
    }

    .avatar {
        width: 42px;
        height: 42px;
        border-radius: 50%;
        object-fit: cover;
        flex-shrink: 0;
        border: 1px solid #ddd;
    }

    .post-body {
        flex: 1;
        min-width: 0;
    }

    .post-meta {
        display: flex;
        align-items: baseline;
        gap: 0.75rem;
        margin-bottom: 0.35rem;
    }

    .username { font-weight: bold; }
    .username:hover { text-decoration: underline; }

    .timestamp { font-size: 12px; color: #888; }

    .content {
        word-break: break-word;
    }

    :global(.content a) {
        color: #111;
        text-decoration: underline;
    }
</style>