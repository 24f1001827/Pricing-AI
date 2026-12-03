<template>
  <n-config-provider :theme-overrides="themeOverrides">
    <n-message-provider>
      <RouterView />
    </n-message-provider>
  </n-config-provider>
</template>

<script setup>
import { NConfigProvider, NMessageProvider } from 'naive-ui'

const themeOverrides = {
  common: {
    primaryColor: '#0d6e52',
    primaryColorHover: '#09543e',
    primaryColorPressed: '#063d2d',
    primaryColorSuppl: '#0d6e52',
    infoColor: '#1d4ed8',
    successColor: '#0d6e52',
    warningColor: '#b45309',
    errorColor: '#be123c',
    borderRadius: '8px',
    borderColor: 'rgba(12, 17, 15, 0.10)',
    textColorBase: '#0c110f',
    textColor1: '#0c110f',
    textColor2: '#3b4440',
    textColor3: '#68736e',
    fontFamily: "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif",
  },
  Button: {
    fontWeightStrong: '600',
    borderRadiusSmall: '7px',
    borderRadiusMedium: '8px',
    borderRadiusLarge: '9px',
    heightMedium: '36px',
    paddingMedium: '0 14px',
  },
  Card: {
    borderRadius: '12px',
    borderColor: 'rgba(12, 17, 15, 0.08)',
  },
  Modal: {
    borderRadius: '14px',
  },
  Input: {
    borderRadius: '8px',
    heightMedium: '36px',
    border: '1px solid rgba(12, 17, 15, 0.14)',
    borderHover: '1px solid #0d6e52',
    borderFocus: '1px solid #0d6e52',
    boxShadowFocus: '0 0 0 3px rgba(13, 110, 82, 0.12)',
  },
  DataTable: {
    thColor: '#fafaf9',
    thTextColor: '#68736e',
    thFontWeight: '650',
    tdColor: '#ffffff',
    tdColorStriped: '#fcfcfb',
    tdColorHover: '#f5f7f6',
    borderColor: 'rgba(12, 17, 15, 0.07)',
  },
  Tag: {
    borderRadius: '6px',
    fontWeightStrong: '600',
  },
  Tabs: {
    tabFontWeightActive: '650',
  },
}
</script>
