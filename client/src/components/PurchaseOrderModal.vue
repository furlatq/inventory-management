<template>
  <Teleport to="body">
    <Transition name="modal">
      <div v-if="isOpen && backlogItem" class="modal-overlay" @click="close">
        <div class="modal-container" role="dialog" aria-modal="true" @click.stop>
          <div class="modal-header">
            <h3 class="modal-title">
              {{ mode === 'view' ? t('purchaseOrder.viewTitle') : t('purchaseOrder.createTitle') }}
            </h3>
            <button class="close-button" :aria-label="t('purchaseOrder.close')" @click="close">
              <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
                <path d="M15 5L5 15M5 5L15 15" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
            </button>
          </div>

          <!-- Create mode -->
          <form v-if="mode !== 'view'" class="modal-form" @submit.prevent="submit">
            <div class="modal-body">
              <div class="item-summary">
                <div class="item-name">{{ translateProductName(backlogItem.item_name) }}</div>
                <div class="item-meta">
                  <span class="item-sku">{{ t('purchaseOrder.sku') }}: {{ backlogItem.item_sku }}</span>
                  <span class="item-shortage">{{ t('purchaseOrder.shortage') }}: {{ shortage }}</span>
                </div>
              </div>

              <div class="form-grid">
                <label class="form-field full">
                  <span class="field-label">{{ t('purchaseOrder.supplier') }}</span>
                  <input v-model="form.supplier_name" type="text" required :disabled="saving" />
                </label>

                <label class="form-field">
                  <span class="field-label">{{ t('purchaseOrder.quantity') }}</span>
                  <input v-model="form.quantity" type="number" min="1" step="1" required :disabled="saving" />
                </label>

                <label class="form-field">
                  <span class="field-label">{{ t('purchaseOrder.unitCost') }}</span>
                  <input v-model="form.unit_cost" type="number" min="0" step="0.01" required :disabled="saving" />
                </label>

                <label class="form-field full">
                  <span class="field-label">{{ t('purchaseOrder.expectedDelivery') }}</span>
                  <input v-model="form.expected_delivery_date" type="date" required :disabled="saving" />
                </label>

                <label class="form-field full">
                  <span class="field-label">{{ t('purchaseOrder.notes') }}</span>
                  <textarea v-model="form.notes" rows="3" :disabled="saving"></textarea>
                </label>
              </div>

              <div v-if="saveError" class="inline-error" role="alert">{{ saveError }}</div>
            </div>

            <div class="modal-footer">
              <button type="button" class="btn-secondary" :disabled="saving" @click="close">
                {{ t('purchaseOrder.cancel') }}
              </button>
              <button type="submit" class="btn-primary" :disabled="saving || !isValid">
                {{ saving ? t('purchaseOrder.saving') : t('purchaseOrder.submit') }}
              </button>
            </div>
          </form>

          <!-- View mode -->
          <template v-else>
            <div class="modal-body">
              <div v-if="loading" class="state-message">{{ t('purchaseOrder.loading') }}</div>
              <div v-else-if="loadError" class="inline-error" role="alert">{{ loadError }}</div>
              <div v-else-if="purchaseOrder" class="info-grid">
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.poId') }}</div>
                  <div class="info-value mono">{{ purchaseOrder.id }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.status') }}</div>
                  <div class="info-value">
                    <span :class="['badge', statusClass]">{{ statusLabel }}</span>
                  </div>
                </div>
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.supplier') }}</div>
                  <div class="info-value">{{ purchaseOrder.supplier_name }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.quantity') }}</div>
                  <div class="info-value">{{ purchaseOrder.quantity }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.unitCost') }}</div>
                  <div class="info-value">{{ formatMoney(purchaseOrder.unit_cost) }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.total') }}</div>
                  <div class="info-value">{{ formatMoney(poTotal) }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.expectedDelivery') }}</div>
                  <div class="info-value">{{ formatDate(purchaseOrder.expected_delivery_date) }}</div>
                </div>
                <div class="info-item">
                  <div class="info-label">{{ t('purchaseOrder.createdDate') }}</div>
                  <div class="info-value">{{ formatDate(purchaseOrder.created_date) }}</div>
                </div>
                <div class="info-item full">
                  <div class="info-label">{{ t('purchaseOrder.notes') }}</div>
                  <div class="info-value notes">{{ purchaseOrder.notes || '-' }}</div>
                </div>
              </div>
            </div>

            <div class="modal-footer">
              <button type="button" class="btn-secondary" @click="close">{{ t('purchaseOrder.close') }}</button>
            </div>
          </template>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script setup>
import { ref, computed, watch, onUnmounted } from 'vue'
import { api } from '../api'
import { useI18n } from '../composables/useI18n'

const { t, translateProductName, currentLocale } = useI18n()

const props = defineProps({
  isOpen: { type: Boolean, default: false },
  backlogItem: { type: Object, default: null },
  mode: { type: String, default: 'create' }
})

const emit = defineEmits(['close', 'po-created'])

const form = ref({ supplier_name: '', quantity: 1, unit_cost: '', expected_delivery_date: '', notes: '' })
const saving = ref(false)
const saveError = ref(null)
const purchaseOrder = ref(null)
const loading = ref(false)
const loadError = ref(null)

const shortage = computed(() => {
  if (!props.backlogItem) return 0
  return Math.max(props.backlogItem.quantity_needed - props.backlogItem.quantity_available, 0)
})

// Inputs are v-model'd as raw strings/numbers; validate on the numeric values
const isValid = computed(() => {
  const f = form.value
  const qty = Number(f.quantity)
  const cost = Number(f.unit_cost)
  return (
    f.supplier_name.trim() !== '' &&
    Number.isFinite(qty) && qty >= 1 &&
    f.unit_cost !== '' && f.unit_cost !== null && Number.isFinite(cost) && cost >= 0 &&
    !!f.expected_delivery_date
  )
})

const poTotal = computed(() =>
  purchaseOrder.value ? purchaseOrder.value.quantity * purchaseOrder.value.unit_cost : 0
)

const statusLabel = computed(() => {
  const s = purchaseOrder.value?.status
  const key = `purchaseOrder.statuses.${s}`
  const label = t(key)
  // t() returns the key itself when missing; fall back to the raw status
  return label === key ? s : label
})

const statusClass = computed(() => {
  const map = { pending: 'warning', ordered: 'info', received: 'success', cancelled: 'danger' }
  return map[purchaseOrder.value?.status] || 'info'
})

const formatMoney = (value) => {
  const n = Number(value)
  if (!Number.isFinite(n)) return '-'
  return n.toLocaleString(currentLocale.value === 'ja' ? 'ja-JP' : 'en-US', {
    style: 'currency',
    currency: 'USD'
  })
}

const formatDate = (value) => {
  if (!value) return '-'
  // Date-only strings ("2026-12-20") are parsed by `new Date` as UTC midnight,
  // which shows as the previous day in timezones west of UTC. Build them as a
  // local date instead so the displayed day matches what was entered.
  const dateOnly = /^(\d{4})-(\d{2})-(\d{2})$/.exec(value)
  const d = dateOnly
    ? new Date(Number(dateOnly[1]), Number(dateOnly[2]) - 1, Number(dateOnly[3]))
    : new Date(value)
  if (isNaN(d.getTime())) return value
  return d.toLocaleDateString(currentLocale.value === 'ja' ? 'ja-JP' : 'en-US', {
    year: 'numeric', month: 'long', day: 'numeric'
  })
}

const close = () => emit('close')

const submit = async () => {
  if (saving.value || !isValid.value) return
  saving.value = true
  saveError.value = null
  try {
    const f = form.value
    const po = await api.createPurchaseOrder({
      backlog_item_id: props.backlogItem.id,
      supplier_name: f.supplier_name.trim(),
      quantity: Number(f.quantity),
      unit_cost: Number(f.unit_cost),
      expected_delivery_date: f.expected_delivery_date,
      notes: f.notes
    })
    emit('po-created', po)
  } catch (err) {
    saveError.value = err.response?.data?.detail || t('purchaseOrder.saveError')
    console.error('Failed to create purchase order:', err)
  } finally {
    saving.value = false
  }
}

const loadPO = async () => {
  loading.value = true
  loadError.value = null
  purchaseOrder.value = null
  const requestedId = props.backlogItem.id
  try {
    const po = await api.getPurchaseOrderByBacklogItem(requestedId)
    // Ignore stale responses if the modal was closed/reopened for another item meanwhile
    if (props.isOpen && props.backlogItem?.id === requestedId) purchaseOrder.value = po
  } catch (err) {
    loadError.value = err.response?.data?.detail || t('purchaseOrder.loadError')
    console.error('Failed to load purchase order:', err)
  } finally {
    loading.value = false
  }
}

const onKeydown = (e) => {
  if (e.key === 'Escape') close()
}

// Reset state and (in view mode) fetch every time the modal opens or targets a different item.
// The Escape listener is only attached while open.
watch(
  () => [props.isOpen, props.backlogItem?.id, props.mode],
  () => {
    if (props.isOpen && props.backlogItem) {
      document.addEventListener('keydown', onKeydown)
      saveError.value = null
      saving.value = false
      form.value = {
        supplier_name: '',
        quantity: shortage.value || 1, // default to the missing units
        unit_cost: '',
        expected_delivery_date: '',
        notes: ''
      }
      if (props.mode === 'view') loadPO()
    } else {
      document.removeEventListener('keydown', onKeydown)
    }
  },
  { immediate: true }
)

onUnmounted(() => document.removeEventListener('keydown', onKeydown))
</script>

<style scoped>
/* Overlay colour comes from the theme token; fallback keeps it visible if the token is not defined yet. */
.modal-overlay {
  position: fixed;
  inset: 0;
  background: var(--color-overlay, rgba(15, 23, 42, 0.5));
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: var(--z-modal);
  padding: var(--space-4);
}

.modal-container {
  background: var(--color-surface);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-lg);
  max-width: 560px;
  width: 100%;
  max-height: 90vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.modal-form {
  display: flex;
  flex-direction: column;
  min-height: 0;
  flex: 1;
}

.modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-4);
  padding: var(--space-5) var(--space-6);
  border-bottom: 1px solid var(--color-border);
}

.modal-title {
  font-size: var(--font-size-lg);
  font-weight: 700;
  color: var(--color-text);
  letter-spacing: -0.025em;
}

.close-button {
  background: none;
  border: none;
  color: var(--color-text-muted);
  cursor: pointer;
  padding: var(--space-2);
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: var(--radius-sm);
  transition: background-color 0.15s ease, color 0.15s ease;
}

.close-button:hover {
  background: var(--color-bg);
  color: var(--color-text);
}

.modal-body {
  flex: 1;
  overflow-y: auto;
  padding: var(--space-6);
}

.modal-footer {
  padding: var(--space-4) var(--space-6);
  border-top: 1px solid var(--color-border);
  display: flex;
  justify-content: flex-end;
  gap: var(--space-3);
}

.btn-secondary,
.btn-primary {
  padding: var(--space-2) var(--space-4);
  border-radius: var(--radius-md);
  font-weight: 500;
  font-size: var(--font-size-sm);
  cursor: pointer;
  transition: background-color 0.15s ease;
  font-family: inherit;
}

.btn-secondary {
  background: var(--color-surface);
  border: 1px solid var(--color-border-strong);
  color: var(--color-text-body);
}

.btn-secondary:hover:not(:disabled) {
  background: var(--color-bg);
}

.btn-primary {
  background: var(--color-primary);
  border: 1px solid var(--color-primary);
  color: var(--color-surface);
}

.btn-primary:hover:not(:disabled) {
  background: var(--color-info-strong);
}

.btn-primary:disabled,
.btn-secondary:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.item-summary {
  padding: var(--space-4);
  background: var(--color-bg);
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  margin-bottom: var(--space-5);
}

.item-name {
  font-size: var(--font-size-md);
  font-weight: 700;
  color: var(--color-text);
  margin-bottom: var(--space-2);
}

.item-meta {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-4);
  font-size: var(--font-size-sm);
  color: var(--color-text-muted);
}

.item-sku {
  font-family: 'Monaco', 'Courier New', monospace;
}

.item-shortage {
  color: var(--color-danger);
  font-weight: 600;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: var(--space-4);
}

.form-field {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.form-field.full,
.info-item.full {
  grid-column: 1 / -1;
}

.field-label,
.info-label {
  font-size: var(--font-size-xs);
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--color-text-muted);
}

.form-field input,
.form-field textarea {
  padding: var(--space-2) var(--space-3);
  background: var(--color-surface);
  color: var(--color-text);
  border: 1px solid var(--color-border-strong);
  border-radius: var(--radius-md);
  font-size: var(--font-size-sm);
  font-family: inherit;
  /* Lets native date/number controls follow the active light/dark scheme */
  color-scheme: inherit;
}

.form-field textarea {
  resize: vertical;
}

.form-field input:focus,
.form-field textarea:focus {
  outline: none;
  border-color: var(--color-primary);
  box-shadow: 0 0 0 3px var(--color-primary-soft);
}

.form-field input:disabled,
.form-field textarea:disabled {
  opacity: 0.6;
}

.inline-error {
  margin-top: var(--space-4);
  padding: var(--space-3) var(--space-4);
  background: var(--color-danger-soft);
  color: var(--color-danger-strong);
  border-radius: var(--radius-md);
  font-size: var(--font-size-sm);
}

.state-message {
  text-align: center;
  color: var(--color-text-muted);
  padding: var(--space-6) 0;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: var(--space-5);
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.info-value {
  font-size: var(--font-size-md);
  color: var(--color-text);
  font-weight: 500;
  overflow-wrap: anywhere;
}

.info-value.mono {
  font-family: 'Monaco', 'Courier New', monospace;
  color: var(--color-primary);
}

.info-value.notes {
  white-space: pre-wrap;
  font-weight: 400;
}

@media (max-width: 480px) {
  .form-grid,
  .info-grid {
    grid-template-columns: minmax(0, 1fr);
  }
}

/* Modal transition animations */
.modal-enter-active,
.modal-leave-active {
  transition: opacity 0.2s ease;
}

.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}

.modal-enter-active .modal-container,
.modal-leave-active .modal-container {
  transition: transform 0.2s ease;
}

.modal-enter-from .modal-container,
.modal-leave-to .modal-container {
  transform: scale(0.95);
}
</style>
