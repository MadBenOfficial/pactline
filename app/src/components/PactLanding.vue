<script setup>
import { PenLine, ArrowUpRight, ShieldCheck } from "lucide-vue-next";
defineProps({ busy:Boolean, error:String }); defineEmits(["connect"]);
</script>
<template>
  <main class="archive-landing">
    <div class="grain"></div>
    <aside class="archive-spine">
      <b>P</b><span>PACTLINE</span><i>STUDIONET / 2026</i>
    </aside>
    <section class="contract-vault">
      <article class="ghost-sheet sheet-three"><small>PL-003 / FULFILLMENT</small><p>Evidence must remain independently reproducible.</p></article>
      <article class="ghost-sheet sheet-two"><small>PL-002 / COUNTERPART</small><p><del>When practicable</del> within thirty days.</p></article>
      <article class="master-sheet">
        <header><span>EXECUTION COPY</span><span>PL-000</span></header>
        <div class="master-index"><span>§01</span><span>§02</span><span>§03</span></div>
        <div class="master-copy">
          <p>INTELLIGENT AGREEMENT INFRASTRUCTURE</p>
          <h1>Terms<br>become<br><em>obligations.</em></h1>
          <blockquote>Negotiate language. Resolve ambiguity. Prove what happened next.</blockquote>
        </div>
        <div class="master-seal"><ShieldCheck/><span>05 AGREEMENTS<br>08 CLAUSES<br>02 OBLIGATIONS</span></div>
        <div class="master-redline">THE PARTIES SHALL <del>ENDEAVOUR TO</del> PUBLISH</div>
      </article>
    </section>
    <aside class="signature-column">
      <div><span>IDENTITY REQUIRED</span><i></i><small>Your wallet is the countersigning party.</small></div>
      <p v-if="error">{{error}}</p>
      <button :disabled="busy" @click="$emit('connect')">
        <PenLine/><span>{{busy?"AWAITING SIGNATURE":"COUNTERSIGN"}}</span><ArrowUpRight/>
      </button>
    </aside>
    <div class="vault-coordinate">ARCHIVE / 05:03:43 / CONTRACT 0x529A…7106</div>
  </main>
</template>
