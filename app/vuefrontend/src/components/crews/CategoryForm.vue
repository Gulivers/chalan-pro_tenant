<template>
  <JRPage>
    <JRPageHeader :title="pageTitle">
      <template v-if="canEditFromView" #actions>
        <JRButton variant="primary" size="sm" @click="goToEdit">
          {{ $t('crews.form.editCategory') }}
        </JRButton>
      </template>
    </JRPageHeader>

    <div class="jr-category-form">
      <p v-if="loading" class="jr-category-form__status" role="status">
        {{ $t('crews.form.loadingCategory') }}
      </p>

      <form
        v-else
        class="jr-category-form__form"
        @submit.prevent="handleSubmit"
        novalidate>
        <JRSection :title="$t('common.sectionDetails')">
          <div class="jr-form-grid">
            <JRField
              v-slot="{ describedby, invalid }"
              :label="$t('common.name')"
              inputId="crew-category-name"
              required
              :error="fieldErrors.name">
              <JRInput
                inputId="crew-category-name"
                v-model="form.name"
                maxlength="100"
                :disabled="isDisabled"
                :invalid="invalid"
                required
                :ariaDescribedby="describedby"
                @update:modelValue="clearFieldError('name')" />
            </JRField>
            <JRField
              :label="$t('crews.form.includeInBudget')"
              inputId="crew-category-budget"
              :hint="$t('crews.form.includeInBudgetHint')">
              <JRCheckbox
                inputId="crew-category-budget"
                v-model="form.include_in_budget"
                :disabled="isDisabled"
                :label="$t('crews.form.includeInBudget')" />
            </JRField>
            <JRField
              :label="$t('crews.form.includeInSchedule')"
              inputId="crew-category-schedule"
              :hint="$t('crews.form.includeInScheduleHint')">
              <JRCheckbox
                inputId="crew-category-schedule"
                v-model="form.include_in_schedule"
                :disabled="isDisabled"
                :label="$t('crews.form.includeInSchedule')" />
            </JRField>
          </div>
        </JRSection>

        <div
          class="jr-category-form__actions jr-category-form__actions--sticky">
          <template v-if="!isViewMode">
            <JRButton type="submit" variant="primary" :disabled="isDisabled">
              {{ submitting ? $t('common.saving') : $t('common.save') }}
            </JRButton>
            <JRButton
              type="button"
              variant="secondary"
              :disabled="submitting"
              @click="goList">
              {{ $t('common.cancel') }}
            </JRButton>
          </template>
          <JRButton
            v-else
            type="button"
            variant="secondary"
            :disabled="submitting"
            @click="goList">
            {{ $t('common.back') }}
          </JRButton>
        </div>
      </form>
    </div>
  </JRPage>
</template>

<script setup>
import axios from "axios";
import Swal from "sweetalert2";
import { onMounted, ref, computed, getCurrentInstance } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useI18n } from "vue-i18n";
import {
  JRPage,
  JRPageHeader,
  JRSection,
  JRField,
  JRInput,
  JRCheckbox,
  JRButton,
} from "@ui";

const { proxy } = getCurrentInstance();
const route = useRoute();
const router = useRouter();
const { t } = useI18n({ useScope: "global" });
const id = route.params.id;
const isViewMode = computed(() => route.name === "crew-category-view");
const isEditMode = computed(() => !!id && !isViewMode.value);

const submitting = ref(false);
const loading = ref(false);
const fieldErrors = ref({});
const form = ref({
  name: "",
  include_in_budget: true,
  include_in_schedule: true,
});

const isDisabled = computed(() => isViewMode.value || submitting.value);
const pageTitle = computed(() => {
  if (isViewMode.value) return t("crews.form.viewCategory");
  if (isEditMode.value) return t("crews.form.editCategoryTitle");
  return t("crews.form.newCategory");
});
const canEditFromView = computed(
  () =>
    isViewMode.value &&
    !!id &&
    !!proxy?.hasPermission?.("crewsapp.change_category")
);

function clearFieldError(key) {
  if (!fieldErrors.value[key]) return;
  const next = { ...fieldErrors.value };
  delete next[key];
  fieldErrors.value = next;
}

function goList() {
  router.push({ name: "crew-categories" });
}

function goToEdit() {
  if (!id) return;
  router.push({ name: "crew-category-edit", params: { id } });
}

async function loadData() {
  if (!id) return;
  loading.value = true;
  try {
    const { data } = await axios.get(`/api/categories/${id}/`);
    form.value = {
      name: data.name || "",
      include_in_budget: data.include_in_budget !== false,
      include_in_schedule: data.include_in_schedule !== false,
    };
  } catch (err) {
    console.error("Load error:", err);
    await Swal.fire(
      t("common.error"),
      t("crews.form.swalLoadCategoryError"),
      "error"
    );
  } finally {
    loading.value = false;
  }
}

function validate() {
  const name = (form.value.name || "").trim();
  form.value.name = name;
  if (!name) {
    fieldErrors.value = { name: "Name is required." };
    Swal.fire(
      t("common.validationError"),
      t("crews.form.swalNameRequiredShort"),
      "warning"
    );
    return false;
  }
  if (name.length > 100) {
    fieldErrors.value = { name: "Name must be at most 100 characters." };
    Swal.fire(
      t("common.validationError"),
      t("crews.form.swalNameMax100"),
      "warning"
    );
    return false;
  }
  return true;
}

async function handleSubmit() {
  if (!validate()) return;
  submitting.value = true;
  fieldErrors.value = {};
  try {
    if (id) {
      await axios.patch(`/api/categories/${id}/`, form.value);
      proxy?.notifyToastSuccess?.(t("crews.form.swalCategoryUpdated"));
    } else {
      await axios.post("/api/categories/", form.value);
      proxy?.notifyToastSuccess?.(t("crews.form.swalCategoryCreated"));
    }
    router.push({ name: "crew-categories" });
  } catch (err) {
    console.error("Save error:", err);
    const nameErr = err.response?.data?.name?.[0];
    if (nameErr) fieldErrors.value = { name: nameErr };
    Swal.fire(
      t("common.error"),
      nameErr || t("crews.form.swalSaveCategoryError"),
      "error"
    );
  } finally {
    submitting.value = false;
  }
}

onMounted(loadData);
</script>

<style scoped>
.jr-category-form__form {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.jr-category-form__status {
  margin: 0;
  font-size: 0.8125rem;
  color: var(--color-jr-muted);
}

.jr-form-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 1rem;
}

@media (min-width: 768px) {
  .jr-form-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

.jr-category-form__actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin-top: 0.25rem;
}

.jr-category-form__actions--sticky {
  position: sticky;
  bottom: 0;
  z-index: 2;
  padding: 0.75rem 0 0.25rem;
  margin-top: 0.5rem;
  background: var(--color-jr-page, #f3f4f6);
  border-top: 1px solid var(--color-jr-border, #e5e7eb);
}
</style>
