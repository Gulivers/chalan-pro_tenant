<template>
  <JRDrawer
    :visible="visible"
    :header="drawerTitle"
    position="right"
    class="jr-wo-items-drawer"
    @update:visible="onVisibleChange">
    <div v-if="template" class="jr-wo-items">
      <div class="jr-wo-items__intro">
        <div class="jr-wo-items__meta">
          <JRBadge
            :value="template.category_name || $t('woWorkflow.generalCategory')"
            severity="info" />
          <JRBadge
            :value="template.is_active ? $t('common.active') : $t('common.inactive')"
            :severity="template.is_active ? 'success' : 'secondary'" />
          <JRBadge
            :value="$t('woWorkflow.itemsCountBadge', { count: items.length })"
            severity="secondary" />
        </div>
        <p v-if="template.description" class="jr-wo-items__desc">
          {{ template.description }}
        </p>
      </div>

      <div v-if="canAdd && !formOpen" class="jr-wo-items__bar">
        <JRButton
          type="button"
          variant="primary-outline"
          size="sm"
          @click="openCreateForm">
          {{ $t('woWorkflow.addChecklistItem') }}
        </JRButton>
      </div>

      <!-- Inline add / edit form -->
      <form
        v-if="formOpen"
        class="jr-wo-items__form"
        novalidate
        @submit.prevent="saveItem">
        <h3 class="jr-wo-items__form-title">
          {{ editingId ? $t('woWorkflow.editChecklistItem') : $t('woWorkflow.newChecklistItem') }}
        </h3>

        <div
          v-if="formBannerError"
          ref="bannerEl"
          class="jr-wo-items__banner"
          role="alert"
          tabindex="-1">
          {{ formBannerError }}
        </div>

        <div class="jr-wo-items__grid-2">
          <JRField
            :label="$t('woWorkflow.fieldSequence')"
            :error="fieldErrors.sequence"
            inputId="wo-item-seq"
            required>
            <template #default="{ invalid, describedby }">
              <JRInput
                inputId="wo-item-seq"
                v-model="form.sequence"
                type="number"
                min="1"
                step="1"
                :invalid="invalid"
                :aria-describedby="describedby || undefined" />
            </template>
          </JRField>

          <JRField
            :label="$t('woWorkflow.fieldCode')"
            :error="fieldErrors.code"
            :hint="$t('woWorkflow.itemCodeHint')"
            inputId="wo-item-code"
            required>
            <template #default="{ invalid, describedby }">
              <JRInput
                inputId="wo-item-code"
                v-model="form.code"
                maxlength="64"
                autocomplete="off"
                :invalid="invalid"
                :aria-describedby="describedby || undefined"
                @update:modelValue="codeTouched = true" />
            </template>
          </JRField>
        </div>

        <JRField
          :label="$t('woWorkflow.fieldName')"
          :error="fieldErrors.name"
          inputId="wo-item-name"
          required>
          <template #default="{ invalid, describedby }">
            <JRInput
              inputId="wo-item-name"
              v-model="form.name"
              maxlength="160"
              :invalid="invalid"
              :aria-describedby="describedby || undefined"
              @update:modelValue="onNameInput" />
          </template>
        </JRField>

        <Message
          v-if="form.is_informational"
          severity="info"
          :closable="false">
          {{ $t('woWorkflow.informationalRule') }}
        </Message>

        <div class="jr-wo-items__checks">
          <JRCheckbox
            inputId="wo-item-req-insp"
            v-model="form.is_required_for_inspection"
            :disabled="form.is_informational"
            :label="$t('woWorkflow.fieldReqInspection')" />
          <JRCheckbox
            inputId="wo-item-req-comp"
            v-model="form.is_required_for_completion"
            :disabled="form.is_informational"
            :label="$t('woWorkflow.fieldReqCompletion')" />
          <JRCheckbox
            inputId="wo-item-info"
            v-model="form.is_informational"
            :label="$t('woWorkflow.fieldInformational')"
            @update:modelValue="onInformationalToggle" />
          <JRCheckbox
            inputId="wo-item-active"
            v-model="form.is_active"
            :label="$t('common.active')" />
        </div>

        <p v-if="fieldErrors.is_informational" class="jr-field__error" role="alert">
          {{ fieldErrors.is_informational }}
        </p>

        <div class="jr-wo-items__form-actions">
          <JRButton
            type="button"
            variant="secondary"
            size="sm"
            :disabled="saving"
            @click="closeForm">
            {{ $t('common.cancel') }}
          </JRButton>
          <JRButton
            type="submit"
            size="sm"
            :disabled="saving">
            {{ saving ? $t('common.saving') : $t('common.save') }}
          </JRButton>
        </div>
      </form>

      <!-- Items list -->
      <p v-if="loading && !items.length" class="jr-wo-items__loading" role="status">
        {{ $t('common.loading') }}
      </p>

      <JREmptyState
        v-else-if="!items.length"
        :title="$t('woWorkflow.emptyItemsTitle')"
        :description="$t('woWorkflow.emptyItemsDesc')">
        <JRButton
          v-if="canAdd && !formOpen"
          type="button"
          variant="primary-outline"
          size="sm"
          @click="openCreateForm">
          {{ $t('woWorkflow.addChecklistItem') }}
        </JRButton>
      </JREmptyState>

      <ul v-else class="jr-wo-items__list">
        <li
          v-for="item in sortedItems"
          :key="item.id"
          class="jr-wo-item"
          :class="{ 'jr-wo-item--inactive': !item.is_active }">
          <div class="jr-wo-item__main">
            <div class="jr-wo-item__head">
              <span class="jr-wo-item__seq">#{{ item.sequence }}</span>
              <span class="jr-wo-item__name">{{ item.name }}</span>
            </div>
            <p class="jr-wo-item__code">{{ item.code }}</p>
            <div class="jr-wo-item__badges">
              <JRBadge
                v-if="item.is_required_for_inspection"
                :value="$t('woWorkflow.badgeInspection')"
                severity="info" />
              <JRBadge
                v-if="item.is_required_for_completion"
                :value="$t('woWorkflow.badgeCompletion')"
                severity="success" />
              <JRBadge
                v-if="item.is_informational"
                :value="$t('woWorkflow.badgeInformational')"
                severity="secondary" />
              <JRBadge
                v-if="!item.is_active"
                :value="$t('common.inactive')"
                severity="secondary" />
            </div>
          </div>
          <div v-if="canChange || canDelete" class="jr-wo-item__actions">
            <JRButton
              v-if="canChange"
              type="button"
              variant="secondary"
              size="sm"
              @click="openEditForm(item)">
              {{ $t('common.edit') }}
            </JRButton>
            <JRButton
              v-if="canDelete"
              type="button"
              variant="danger"
              size="sm"
              @click="askDelete(item)">
              {{ $t('common.delete') }}
            </JRButton>
          </div>
        </li>
      </ul>
    </div>

    <template #footer>
      <div class="jr-wo-items__footer">
        <JRButton
          type="button"
          variant="secondary"
          @click="onVisibleChange(false)">
          {{ $t('common.close') }}
        </JRButton>
      </div>
    </template>

    <JRDialog
      :visible="deleteVisible"
      :header="$t('woWorkflow.deleteItemTitle')"
      :message="deleteMessage"
      :cancelLabel="$t('common.cancel')"
      :confirmLabel="$t('common.delete')"
      confirmVariant="danger"
      :confirmDisabled="deleting"
      @update:visible="deleteVisible = $event"
      @confirm="confirmDelete" />
  </JRDrawer>
</template>

<script setup>
import { ref, computed, watch, nextTick, getCurrentInstance } from "vue";
import axios from "axios";
import Message from "primevue/message";
import {
  JRDrawer,
  JRDialog,
  JRButton,
  JRBadge,
  JRField,
  JRInput,
  JRCheckbox,
  JREmptyState,
} from "@ui";

const ITEMS_ENDPOINT = "/api/work-order-progress-items/";

const props = defineProps({
  visible: { type: Boolean, default: false },
  template: { type: Object, default: null },
});

const emit = defineEmits(["update:visible", "changed"]);

const { proxy } = getCurrentInstance();

const items = ref([]);
const loading = ref(false);
const formOpen = ref(false);
const editingId = ref(null);
const codeTouched = ref(false);
const saving = ref(false);
const formBannerError = ref("");
const fieldErrors = ref({});
const bannerEl = ref(null);

const deleteVisible = ref(false);
const pendingDelete = ref(null);
const deleting = ref(false);

const form = ref({
  sequence: 1,
  code: "",
  name: "",
  is_required_for_inspection: false,
  is_required_for_completion: true,
  is_informational: false,
  is_active: true,
});

const canAdd = computed(
  () => !!proxy?.hasPermission?.("appschedule.add_workorderprogressitem")
);
const canChange = computed(
  () => !!proxy?.hasPermission?.("appschedule.change_workorderprogressitem")
);
const canDelete = computed(
  () => !!proxy?.hasPermission?.("appschedule.delete_workorderprogressitem")
);

const drawerTitle = computed(() => {
  if (!props.template) return proxy?.$t?.("woWorkflow.checklistItemsTitle") || "Checklist Items";
  return proxy?.$t?.("woWorkflow.checklistItemsFor", { name: props.template.name }) || props.template.name;
});

const sortedItems = computed(() =>
  [...items.value].sort((a, b) => (a.sequence ?? 0) - (b.sequence ?? 0) || a.id - b.id)
);

const deleteMessage = computed(() =>
  pendingDelete.value
    ? proxy?.$t?.("woWorkflow.deleteItemConfirm", { name: pendingDelete.value.name })
    : ""
);

function slugifyCode(text) {
  return String(text || "")
    .toLowerCase()
    .trim()
    .replace(/[^a-z0-9]+/g, "_")
    .replace(/^_+|_+$/g, "")
    .slice(0, 64);
}

function nextSequence() {
  if (!items.value.length) return 1;
  return Math.max(...items.value.map((i) => Number(i.sequence) || 0)) + 1;
}

async function loadItems() {
  if (!props.template?.id) {
    items.value = [];
    return;
  }
  loading.value = true;
  try {
    const { data } = await axios.get(ITEMS_ENDPOINT, {
      params: { template: props.template.id },
    });
    const list = Array.isArray(data) ? data : data?.results || [];
    items.value = list;
  } catch (err) {
    items.value = [];
    proxy?.notifyToastError?.(
      err?.response?.data?.detail || proxy?.$t?.("woWorkflow.loadItemsError")
    );
  } finally {
    loading.value = false;
  }
}

watch(
  () => [props.visible, props.template?.id],
  ([vis, tid]) => {
    closeForm();
    if (vis && tid) {
      loadItems();
    }
  },
  { immediate: true }
);

function onVisibleChange(val) {
  emit("update:visible", val);
}

function openCreateForm() {
  editingId.value = null;
  codeTouched.value = false;
  fieldErrors.value = {};
  formBannerError.value = "";
  form.value = {
    sequence: nextSequence(),
    code: "",
    name: "",
    is_required_for_inspection: false,
    is_required_for_completion: true,
    is_informational: false,
    is_active: true,
  };
  formOpen.value = true;
}

function openEditForm(item) {
  editingId.value = item.id;
  codeTouched.value = true;
  fieldErrors.value = {};
  formBannerError.value = "";
  form.value = {
    sequence: item.sequence,
    code: item.code || "",
    name: item.name || "",
    is_required_for_inspection: !!item.is_required_for_inspection,
    is_required_for_completion: !!item.is_required_for_completion,
    is_informational: !!item.is_informational,
    is_active: item.is_active !== false,
  };
  formOpen.value = true;
}

function closeForm() {
  formOpen.value = false;
  editingId.value = null;
  fieldErrors.value = {};
  formBannerError.value = "";
}

function onNameInput(val) {
  if (!editingId.value && !codeTouched.value) {
    form.value.code = slugifyCode(val);
  }
}

function onInformationalToggle(val) {
  if (val) {
    form.value.is_required_for_inspection = false;
    form.value.is_required_for_completion = false;
  }
}

function validateClient() {
  const errs = {};
  const seq = Number(form.value.sequence);
  if (!Number.isInteger(seq) || seq < 1) {
    errs.sequence = proxy?.$t?.("woWorkflow.errSequencePositive");
  }
  if (!String(form.value.code || "").trim()) {
    errs.code = proxy?.$t?.("woWorkflow.errCodeRequired");
  }
  if (!String(form.value.name || "").trim()) {
    errs.name = proxy?.$t?.("woWorkflow.errNameRequired");
  }
  if (
    form.value.is_informational &&
    (form.value.is_required_for_inspection || form.value.is_required_for_completion)
  ) {
    errs.is_informational = proxy?.$t?.("woWorkflow.informationalRule");
  }
  fieldErrors.value = errs;
  return Object.keys(errs).length === 0;
}

function applyApiErrors(err) {
  const data = err?.response?.data;
  if (data && typeof data === "object" && !Array.isArray(data)) {
    const next = {};
    const bannerParts = [];
    for (const [key, val] of Object.entries(data)) {
      const msg = Array.isArray(val) ? val.join(" ") : String(val);
      if (["sequence", "code", "name", "is_informational"].includes(key)) {
        next[key] = msg;
      } else {
        bannerParts.push(msg);
      }
    }
    fieldErrors.value = next;
    formBannerError.value =
      bannerParts.join(" ") ||
      (Object.keys(next).length ? "" : proxy?.$t?.("woWorkflow.saveError"));
  } else if (Array.isArray(data)) {
    formBannerError.value = data.join(" ");
  } else {
    formBannerError.value = proxy?.$t?.("woWorkflow.saveError");
  }
  nextTick(() => {
    if (formBannerError.value && bannerEl.value) {
      bannerEl.value.focus();
    }
  });
}

async function saveItem() {
  formBannerError.value = "";
  if (!validateClient()) return;
  saving.value = true;
  const payload = {
    template: props.template.id,
    sequence: Number(form.value.sequence),
    code: String(form.value.code).trim(),
    name: String(form.value.name).trim(),
    is_required_for_inspection: !!form.value.is_required_for_inspection,
    is_required_for_completion: !!form.value.is_required_for_completion,
    is_informational: !!form.value.is_informational,
    is_active: !!form.value.is_active,
  };
  try {
    if (editingId.value) {
      await axios.patch(`${ITEMS_ENDPOINT}${editingId.value}/`, payload);
      proxy?.notifyToastSuccess?.(proxy?.$t?.("woWorkflow.itemUpdated"));
    } else {
      await axios.post(ITEMS_ENDPOINT, payload);
      proxy?.notifyToastSuccess?.(proxy?.$t?.("woWorkflow.itemCreated"));
    }
    closeForm();
    await loadItems();
    emit("changed");
  } catch (err) {
    applyApiErrors(err);
  } finally {
    saving.value = false;
  }
}

function askDelete(item) {
  pendingDelete.value = item;
  deleteVisible.value = true;
}

async function confirmDelete() {
  const target = pendingDelete.value;
  if (!target) return;
  deleting.value = true;
  try {
    await axios.delete(`${ITEMS_ENDPOINT}${target.id}/`);
    deleteVisible.value = false;
    pendingDelete.value = null;
    proxy?.notifyToastSuccess?.(proxy?.$t?.("woWorkflow.itemDeleted"));
    await loadItems();
    emit("changed");
  } catch (err) {
    const detail =
      err?.response?.data?.detail ||
      (Array.isArray(err?.response?.data) ? err.response.data.join(" ") : null) ||
      proxy?.$t?.("woWorkflow.deleteError");
    proxy?.notifyToastError?.(detail);
  } finally {
    deleting.value = false;
  }
}
</script>

<style scoped>
.jr-wo-items {
  display: flex;
  flex-direction: column;
  gap: 0.9rem;
}

.jr-wo-items__intro {
  display: flex;
  flex-direction: column;
  gap: 0.4rem;
  padding-bottom: 0.75rem;
  border-bottom: 1px solid var(--color-jr-border, #e5e7eb);
}

.jr-wo-items__meta {
  display: flex;
  flex-wrap: wrap;
  gap: 0.35rem;
}

.jr-wo-items__desc {
  margin: 0;
  font-size: 0.8125rem;
  color: var(--color-jr-muted, #4b5563);
  line-height: 1.45;
}

.jr-wo-items__bar {
  display: flex;
  justify-content: flex-start;
}

.jr-wo-items__form {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  padding: 0.85rem;
  border: 1px solid var(--color-jr-border, #e5e7eb);
  background: var(--color-jr-surface-muted, #f9fafb);
}

.jr-wo-items__form-title {
  margin: 0;
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--color-jr-text, #111827);
}

.jr-wo-items__banner {
  padding: 0.5rem 0.65rem;
  font-size: 0.8125rem;
  font-weight: 600;
  color: var(--color-jr-danger-text, #991b1b);
  background: var(--color-jr-danger-subtle, #fee2e2);
}

.jr-wo-items__grid-2 {
  display: grid;
  grid-template-columns: 7rem minmax(0, 1fr);
  gap: 0.75rem;
}

.jr-wo-items__checks {
  display: flex;
  flex-direction: column;
  gap: 0.45rem;
}

.jr-wo-items__form-actions {
  display: flex;
  justify-content: flex-end;
  gap: 0.5rem;
  padding-top: 0.35rem;
}

.jr-wo-items__loading {
  margin: 0;
  font-size: 0.8125rem;
  color: var(--color-jr-muted, #4b5563);
}

.jr-wo-items__list {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.jr-wo-item {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 0.75rem;
  padding: 0.65rem 0.75rem;
  border: 1px solid var(--color-jr-border, #e5e7eb);
  background: var(--color-jr-surface, #ffffff);
}

.jr-wo-item--inactive {
  opacity: 0.72;
}

.jr-wo-item__main {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  min-width: 0;
}

.jr-wo-item__head {
  display: flex;
  align-items: baseline;
  gap: 0.4rem;
}

.jr-wo-item__seq {
  font-size: 0.75rem;
  font-weight: 600;
  color: var(--color-jr-muted, #4b5563);
  font-variant-numeric: tabular-nums;
}

.jr-wo-item__name {
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--color-jr-text, #111827);
  word-break: break-word;
}

.jr-wo-item__code {
  margin: 0;
  font-size: 0.75rem;
  font-variant-numeric: tabular-nums;
  letter-spacing: 0.01em;
  color: var(--color-jr-muted);
}

.jr-wo-item__badges {
  display: flex;
  flex-wrap: wrap;
  gap: 0.3rem;
  margin-top: 0.15rem;
}

.jr-wo-item__actions {
  display: flex;
  flex-shrink: 0;
  gap: 0.35rem;
}

.jr-wo-items__footer {
  display: flex;
  justify-content: flex-end;
  width: 100%;
}

@media (max-width: 480px) {
  .jr-wo-items__grid-2 {
    grid-template-columns: 1fr;
  }
  .jr-wo-item {
    flex-direction: column;
  }
}
</style>

<style>
/* Portal to body — half viewport on desktop/tablet, full width on phone. */
.p-drawer.jr-wo-items-drawer {
  width: 50vw;
  min-width: 24rem;
}

@media (max-width: 767.98px) {
  .p-drawer.jr-wo-items-drawer {
    width: 100vw;
    min-width: 0;
    max-width: 100vw;
  }
}
</style>
