<script lang="ts">
  import { onMount } from 'svelte';
  // Latin first. The Chinese faces are cut into hundreds of slices whose index alone is 200 kB, so they follow after the first paint.
  import '@fontsource/dela-gothic-one/latin-400.css';
  import '@fontsource/fusion-pixel-12px-monospaced-tc/latin-400.css';
  import '@fontsource/schibsted-grotesk/latin-400.css';
  import '@fontsource/schibsted-grotesk/latin-700.css';
  import '@fontsource/courier-prime/latin-400.css';
  import '@fontsource/courier-prime/latin-700.css';
  import '../app.css';
  let { children } = $props();
  onMount(() => { void import('../lib/ui/fonts-zh'); });
</script>
{@render children()}
