<!--
  Copyright (c) 2023-2024 Rackslab

  This file is part of Slurm-web.

  SPDX-License-Identifier: MIT
-->

<script setup lang="ts">
import { onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useRuntimeStore } from '@/stores/runtime'
import { useGatewayAPI } from '@/composables/GatewayAPI'
import { AuthenticationError } from '@/composables/HTTPErrors'

const route = useRoute()
const authStore = useAuthStore()
const runtimeStore = useRuntimeStore()
const gateway = useGatewayAPI()

onMounted(async () => {
  const code = route.query.code as string | undefined
  const state = route.query.state as string | undefined
  const error = route.query.error as string | undefined

  if (error) {
    runtimeStore.reportError(`OIDC provider error: ${error}`)
    return
  }

  if (!code || !state) {
    runtimeStore.reportError('OIDC callback is missing code or state parameter')
    return
  }

  const savedState = sessionStorage.getItem('oidc_state')
  if (!savedState || savedState !== state) {
    runtimeStore.reportError('OIDC state mismatch — possible CSRF attack')
    return
  }
  sessionStorage.removeItem('oidc_state')

  try {
    const response = await gateway.oidcCallback(code, state)
    authStore.login(response.token, response.login, response.fullname, response.groups)
  } catch (err) {
    if (err instanceof AuthenticationError) {
      runtimeStore.reportError(`Authentication error: ${err.message}`)
    } else if (err instanceof Error) {
      runtimeStore.reportError(`Unexpected error: ${err.message}`)
    }
  }
})
</script>

<template>
  <main>
    <section class="bg-slurmweb-light dark:bg-gray-900">
      <div class="mx-auto flex h-screen flex-col items-center justify-center px-6 py-4 lg:py-0">
        <div
          class="w-full rounded-lg bg-white shadow-sm sm:max-w-md dark:border dark:border-gray-700 dark:bg-gray-800"
        >
          <div class="space-y-4 p-6 sm:p-8 md:space-y-6">
            <img src="/logo/slurm-web_logo.png" class="m-auto mb-8 block dark:hidden" />
            <img src="/logo/slurm-web_logo_dark.png" class="m-auto mb-8 hidden dark:block" />
            <div class="flex items-center justify-center space-x-3">
              <svg
                class="h-6 w-6 animate-spin text-gray-500 dark:text-gray-400"
                xmlns="http://www.w3.org/2000/svg"
                fill="none"
                viewBox="0 0 24 24"
              >
                <circle
                  class="opacity-25"
                  cx="12"
                  cy="12"
                  r="10"
                  stroke="currentColor"
                  stroke-width="4"
                ></circle>
                <path
                  class="opacity-75"
                  fill="currentColor"
                  d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                ></path>
              </svg>
              <span class="text-sm text-gray-600 dark:text-gray-300">Completing sign-in…</span>
            </div>
          </div>
        </div>
      </div>
    </section>
  </main>
</template>
