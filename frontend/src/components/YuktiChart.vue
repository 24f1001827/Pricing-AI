<template>
  <div class="yukti-chart-host" :style="{ height }">
    <VChart :option="mergedOption" autoresize class="yukti-echart" />
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { LineChart, BarChart } from 'echarts/charts'
import {
  GridComponent,
  TooltipComponent,
  LegendComponent,
  MarkLineComponent,
  MarkPointComponent,
} from 'echarts/components'
import VChart from 'vue-echarts'
import { useUiStore } from '@/stores/ui'

use([
  CanvasRenderer,
  LineChart,
  BarChart,
  GridComponent,
  TooltipComponent,
  LegendComponent,
  MarkLineComponent,
  MarkPointComponent,
])

const props = defineProps({
  option: { type: Object, required: true },
  height: { type: String, default: '280px' },
})

const uiStore = useUiStore()

const mergedOption = computed(() => {
  const dark = uiStore.isDark
  const axisLabelColor = dark ? '#7c8698' : '#64748b'
  const splitLineColor = dark ? 'rgba(255, 255, 255, 0.06)' : 'rgba(15, 23, 42, 0.06)'
  const tooltipBg = dark ? 'rgba(17, 21, 30, 0.95)' : 'rgba(255, 255, 255, 0.96)'
  const tooltipBorder = dark ? 'rgba(255, 255, 255, 0.12)' : 'rgba(15, 23, 42, 0.10)'
  const tooltipText = dark ? '#f3f5f8' : '#0f172a'

  const base = props.option || {}

  const patchAxes = (axes) => {
    if (!axes) return axes
    const list = Array.isArray(axes) ? axes : [axes]
    const patched = list.map((ax) => ({
      ...ax,
      axisLine: { show: false, ...ax.axisLine },
      axisTick: { show: false, ...ax.axisTick },
      axisLabel: {
        color: axisLabelColor,
        fontSize: 11,
        fontFamily: 'JetBrains Mono, Inter, sans-serif',
        ...ax.axisLabel,
      },
      splitLine: ax.type === 'category'
        ? { show: false, ...ax.splitLine }
        : {
            show: ax.splitLine?.show ?? true,
            lineStyle: { color: splitLineColor, type: 'dashed', ...ax.splitLine?.lineStyle },
          },
    }))
    return Array.isArray(axes) ? patched : patched[0]
  }

  return {
    backgroundColor: 'transparent',
    textStyle: {
      fontFamily: 'Inter, -apple-system, sans-serif',
    },
    grid: {
      top: 34,
      right: 18,
      bottom: 24,
      left: 12,
      containLabel: true,
      ...base.grid,
    },
    tooltip: {
      trigger: 'axis',
      backgroundColor: tooltipBg,
      borderColor: tooltipBorder,
      borderWidth: 1,
      padding: [10, 14],
      textStyle: { color: tooltipText, fontSize: 12 },
      axisPointer: {
        type: 'cross',
        lineStyle: { color: dark ? 'rgba(16, 185, 129, 0.4)' : 'rgba(5, 150, 105, 0.35)', width: 1 },
        crossStyle: { color: dark ? 'rgba(255, 255, 255, 0.18)' : 'rgba(15, 23, 42, 0.18)' },
        label: {
          backgroundColor: dark ? '#171c28' : '#0f172a',
          color: '#f3f5f8',
          fontSize: 10.5,
          fontFamily: 'JetBrains Mono, monospace',
        },
      },
      ...base.tooltip,
    },
    legend: base.legend
      ? {
          top: 0,
          right: 4,
          icon: 'circle',
          itemWidth: 8,
          itemHeight: 8,
          textStyle: { color: axisLabelColor, fontSize: 11.5 },
          ...base.legend,
        }
      : undefined,
    ...base,
    xAxis: patchAxes(base.xAxis),
    yAxis: patchAxes(base.yAxis),
  }
})
</script>

<style scoped>
.yukti-chart-host {
  width: 100%;
  position: relative;
}

.yukti-echart {
  width: 100%;
  height: 100%;
}
</style>
