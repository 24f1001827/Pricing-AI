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
    primaryColor: '#146c53',
    primaryColorHover: '#0e523f',
    primaryColorPressed: '#093d2f',
    primaryColorSuppl: '#146c53',
    borderRadius: '10px',
    borderColor: '#e1e8e4',
    textColorBase: '#0f1f1a',
    textColor2: '#4a5d56',
    textColor3: '#73867f',
    fontFamily: "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif",
  },
  Button: {
    fontWeightStrong: '650',
    borderRadiusMedium: '9px',
    borderRadiusLarge: '10px',
  },
  Card: {
    borderRadius: '14px',
    borderColor: '#e1e8e4',
  },
  Input: {
    borderRadius: '9px',
    borderHover: '1px solid #146c53',
    borderFocus: '1px solid #146c53',
    boxShadowFocus: '0 0 0 3px rgba(20, 108, 83, 0.14)',
  },
  DataTable: {
    thColor: '#f6f8f7',
    thTextColor: '#4a5d56',
    thFontWeight: '650',
    tdColorHover: '#f6f9f7',
    borderColor: '#e1e8e4',
  },
}
</script>
