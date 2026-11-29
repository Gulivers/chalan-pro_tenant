<template>
  <JRPage>
    <JRPageHeader :title="pageTitle">
      <template v-if="canEditFromView" #actions>
        <JRButton variant="primary" size="sm" @click="goToEdit">
          {{ $t('workPrices.editPrice') }}
        </JRButton>
      </template>
    </JRPageHeader>

    <form class="jr-workprice-form" @submit.prevent="createOrUpdatePrice" novalidate>
      <JRSection :title="$t('workPrices.details')">
        <div class="jr-form-grid">
          <JRField
            v-slot="{ describedby, invalid }"
            :label="$t('workPrices.name')"
            required
            inputId="workprice-name"
            :error="fieldErrors.name">
            <JRInput
              inputId="workprice-name"
              v-model="newPrice.name"
              :placeholder="$t('workPrices.enterDescription')"
              :disabled="isReadOnly"
              :invalid="invalid"
              :ariaDescribedby="describedby" />
          </JRField>

          <JRField
            v-slot="{ describedby, invalid }"
            :label="$t('workPrices.unitPriceType')"
            required
            inputId="workprice-unit"
            :error="fieldErrors.unit_price">
            <JRSelect
              inputId="workprice-unit"
              v-model="newPrice.unit_price"
              :options="unitPriceOptions"
              optionLabel="label"
              optionValue="value"
              :placeholder="$t('workPrices.selectUnitPriceType')"
              :disabled="isReadOnly"
              :invalid="invalid"
              :ariaDescribedby="describedby" />
          </JRField>
        </div>
      </JRSection>

      <JRSection :title="$t('workPrices.amountsByJobType')">
        <p v-if="!categoryAmountRows.length" class="jr-workprice-form__status" role="status">
          {{ $t('workPrices.noCategories') }}
        </p>
        <div v-else class="jr-form-grid">
          <JRField
            v-for="row in categoryAmountRows"
            :key="'cat-amt-' + row.category_id"
            v-slot="{ describedby, invalid }"
            :label="row.category_name"
            :inputId="'workprice-amt-' + row.category_id"
            class="jr-workprice-form__money">
            <InputNumber
              v-model="row.amount"
              :inputId="'workprice-amt-' + row.category_id"
              mode="decimal"
              locale="en-US"
              :min="0"
              :minFractionDigits="2"
              :maxFractionDigits="2"
              :disabled="isReadOnly"
              :invalid="invalid"
              :inputProps="moneyInputProps(describedby, invalid)"
              fluid
              @update:modelValue="(v) => onCategoryAmountUpdate(row, v)" />
          </JRField>
        </div>
      </JRSection>

      <JRSection :title="$t('workPrices.builders')">
        <p
          v-if="fieldErrors.builders"
          id="workprice-builders-error"
          class="jr-workprice-form__builders-error"
          role="alert">
          {{ fieldErrors.builders }}
        </p>
        <div class="jr-workprice-form__toolbar">
          <div class="jr-workprice-form__search">
            <label class="jr-sr-only" for="workprice-builder-filter">
              {{ $t('workPrices.filterBuilders') }}
            </label>
            <JRInput
              inputId="workprice-builder-filter"
              v-model="builderFilter"
              type="search"
              :placeholder="$t('workPrices.filterBuildersPlaceholder')"
              autocomplete="off"
              :disabled="isReadOnly" />
          </div>
          <div v-if="!isReadOnly" class="jr-workprice-form__bulk">
            <JRButton
              type="button"
              variant="ghost"
              size="sm"
              :disabled="buildersLoading || !filteredBuilders.length"
              @click="selectAll">
              {{ $t('workPrices.selectAll') }}
            </JRButton>
            <JRButton
              type="button"
              variant="ghost"
              size="sm"
              :disabled="buildersLoading || !selectedIds.length"
              @click="clearAll">
              {{ $t('workPrices.clear') }}
            </JRButton>
          </div>
        </div>

        <p v-if="buildersLoading" class="jr-workprice-form__status" role="status">
          {{ $t('workPrices.loadingBuilders') }}
        </p>

        <div
          v-else-if="filteredBuilders.length"
          class="jr-assign-grid"
          :class="{ 'jr-assign-grid--invalid': !!fieldErrors.builders }"
          role="group"
          :aria-label="$t('workPrices.ariaBuilders')"
          :aria-describedby="fieldErrors.builders ? 'workprice-builders-error' : undefined">
          <JRCheckbox
            v-for="builder in filteredBuilders"
            :key="builder.id"
            :inputId="`workprice-builder-${builder.id}`"
            class="jr-assign-grid__item"
            :modelValue="isSelected(builder.id)"
            :disabled="isReadOnly"
            :label="builder.name"
            @update:modelValue="(checked) => toggleBuilder(builder.id, checked)" />
        </div>
        <JREmptyState
          v-else
          :title="buildersEmptyTitle"
          :description="buildersEmptyDescription" />
      </JRSection>

      <div class="jr-workprice-form__actions">
        <template v-if="!isReadOnly">
          <JRButton type="submit" variant="primary" :disabled="saving">
            {{ saving ? $t('common.saving') : $t('common.save') }}
          </JRButton>
          <JRButton type="button" variant="secondary" :disabled="saving" @click="goList">
            {{ $t('common.cancel') }}
          </JRButton>
        </template>
        <JRButton v-else type="button" variant="secondary" @click="goList">
          {{ $t('common.backToList') }}
        </JRButton>
      </div>
    </form>
  </JRPage>
</template>

<script>
import axios from "axios";
import InputNumber from "primevue/inputnumber";
import {
  JRPage,
  JRPageHeader,
  JRSection,
  JRField,
  JRInput,
  JRSelect,
  JRButton,
  JRCheckbox,
  JREmptyState,
} from "@ui";

/** Coerce to 2-decimal money; null/empty → 0.00 for DecimalField. */
function toMoney(value) {
  if (value === null || value === undefined || value === "") return 0.0;
  const n = Number(value);
  if (!Number.isFinite(n)) return 0.0;
  return Number(n.toFixed(2));
}

export default {
  name: "WorkPricesFormView",
  components: {
    InputNumber,
    JRPage,
    JRPageHeader,
    JRSection,
    JRField,
    JRInput,
    JRSelect,
    JRButton,
    JRCheckbox,
    JREmptyState,
  },
  data() {
    return {
      newPrice: {
        name: "",
        unit_price: "",
      },
      categoryAmountRows: [],
      isNewPrice: true,
      availableBuilders: [],
      selectedIds: [],
      builderFilter: "",
      fieldErrors: {},
      saving: false,
      buildersLoading: false,
      categoriesLoading: false,
      unitPriceOptions: [
        { label: "Ea", value: "Ea" },
        { label: "Total", value: "Total" },
      ],
    };
  },
  computed: {
    isReadOnly() {
      return this.$route.name === "work-prices-view";
    },
    canEditFromView() {
      const id = this.$route.params.id;
      return (
        this.isReadOnly &&
        !!id &&
        !!this.hasPermission?.("ctrctsapp.change_workprice")
      );
    },
    pageTitle() {
      if (this.isReadOnly) return this.$t("workPrices.viewTitle");
      return this.isNewPrice
        ? this.$t("workPrices.newTitle")
        : this.$t("workPrices.editTitle");
    },
    filteredBuilders() {
      const q = this.builderFilter.trim().toLowerCase();
      if (!q) return this.availableBuilders;
      return this.availableBuilders.filter((b) =>
        (b.name || "").toLowerCase().includes(q)
      );
    },
    buildersEmptyTitle() {
      if (this.builderFilter.trim() && this.availableBuilders.length) {
        return this.$t("workPrices.noMatchingBuilders");
      }
      return this.$t("workPrices.noBuilders");
    },
    buildersEmptyDescription() {
      if (this.builderFilter.trim() && this.availableBuilders.length) {
        return this.$t("workPrices.noBuildersMatch", {
          query: this.builderFilter.trim(),
        });
      }
      return this.$t("workPrices.noBuildersYet");
    },
  },
  mounted() {
    this.fetchAvailableBuilders();
    this.loadCategories().then(() => this.fetchPriceToUpdate());
  },
  methods: {
    moneyInputProps(describedby, invalid) {
      const props = {};
      if (describedby) props["aria-describedby"] = describedby;
      if (invalid) props["aria-invalid"] = "true";
      return Object.keys(props).length ? props : undefined;
    },
    onMoneyUpdate(field, value) {
      this.newPrice[field] = toMoney(value);
    },
    onCategoryAmountUpdate(row, value) {
      row.amount = toMoney(value);
    },
    async loadCategories() {
      this.categoriesLoading = true;
      try {
        const { data } = await axios.get("/api/categories/", {
          params: { ordering: "name", page_size: 500 },
        });
        const list = Array.isArray(data) ? data : data?.results || [];
        const existing = new Map(
          (this.categoryAmountRows || []).map((r) => [r.category_id, r.amount])
        );
        this.categoryAmountRows = list
          .filter((c) => c && c.id != null)
          .map((c) => ({
            category_id: c.id,
            category_name: c.name || String(c.id),
            amount: existing.has(c.id) ? existing.get(c.id) : 0,
          }));
      } catch (e) {
        console.error("Error loading categories:", e);
        this.notifyError?.(this.$t("workPrices.loadCategoriesError"));
        this.categoryAmountRows = [];
      } finally {
        this.categoriesLoading = false;
      }
    },
    goList() {
      this.$router.push({ name: "work-prices" });
    },
    goToEdit() {
      const id = this.$route.params.id;
      if (!id) return;
      this.$router.push({ name: "work-prices-edit", params: { id } });
    },
    isSelected(id) {
      return this.selectedIds.includes(id);
    },
    toggleBuilder(id, checked) {
      if (checked) {
        if (!this.selectedIds.includes(id)) {
          this.selectedIds = [...this.selectedIds, id];
        }
        if (this.fieldErrors.builders) {
          const next = { ...this.fieldErrors };
          delete next.builders;
          this.fieldErrors = next;
        }
        return;
      }
      this.selectedIds = this.selectedIds.filter((x) => x !== id);
    },
    selectAll() {
      const ids = new Set(this.selectedIds);
      this.filteredBuilders.forEach((b) => ids.add(b.id));
      this.selectedIds = Array.from(ids);
      if (this.fieldErrors.builders) {
        const next = { ...this.fieldErrors };
        delete next.builders;
        this.fieldErrors = next;
      }
    },
    clearAll() {
      if (!this.builderFilter.trim()) {
        this.selectedIds = [];
        return;
      }
      const filteredIds = new Set(this.filteredBuilders.map((b) => b.id));
      this.selectedIds = this.selectedIds.filter((id) => !filteredIds.has(id));
    },
    fetchPriceToUpdate() {
      const idToUpdate = this.$route.params.id;
      if (!idToUpdate) return;
      this.isNewPrice = false;
      axios
        .get(`/api/workprice/${idToUpdate}/`)
        .then((response) => {
          const editData = response.data;
          this.newPrice = {
            name: editData.name,
            unit_price: editData.unit_price,
          };
          const byCat = editData.amount_by_category || {};
          if (Array.isArray(editData.amounts) && editData.amounts.length) {
            const map = new Map(
              editData.amounts.map((a) => [a.category_id, toMoney(a.amount)])
            );
            this.categoryAmountRows = this.categoryAmountRows.map((row) => ({
              ...row,
              amount: map.has(row.category_id)
                ? map.get(row.category_id)
                : toMoney(byCat[String(row.category_id)] ?? byCat[row.category_id] ?? 0),
            }));
          } else {
            this.categoryAmountRows = this.categoryAmountRows.map((row) => ({
              ...row,
              amount: toMoney(byCat[String(row.category_id)] ?? byCat[row.category_id] ?? 0),
            }));
          }
          this.applySelectedBuilderIds(editData.builders || []);
        })
        .catch((error) => {
          console.error("Error fetching data for editing:", error);
          this.notifyError?.(this.$t("workPrices.loadOneError"));
        });
    },
    fetchAvailableBuilders() {
      this.buildersLoading = true;
      axios
        .get("/api/builder/")
        .then((response) => {
          this.availableBuilders = Array.isArray(response.data)
            ? response.data
            : response.data?.results || [];
        })
        .catch((error) => {
          console.error("Error fetching available builders:", error);
          this.notifyError?.(this.$t("workPrices.loadBuildersError"));
        })
        .finally(() => {
          this.buildersLoading = false;
        });
    },
    applySelectedBuilderIds(ids) {
      this.selectedIds = (ids || [])
        .map((id) => (typeof id === "object" ? id.id : id))
        .filter((id) => id != null);
    },
    focusFirstInvalid() {
      this.$nextTick(() => {
        if (this.fieldErrors.name) {
          document.getElementById("workprice-name")?.focus();
          return;
        }
        if (this.fieldErrors.unit_price) {
          document.getElementById("workprice-unit")?.focus();
          return;
        }
        if (this.fieldErrors.builders) {
          document.getElementById("workprice-builder-filter")?.focus();
        }
      });
    },
    validate() {
      this.fieldErrors = {};
      let ok = true;
      if (!this.newPrice.name || !String(this.newPrice.name).trim()) {
        this.fieldErrors.name = this.$t("workPrices.nameRequired");
        ok = false;
      }
      if (!this.newPrice.unit_price) {
        this.fieldErrors.unit_price = this.$t("workPrices.unitPriceRequired");
        ok = false;
      }
      // New Piece Work Price must assign at least one builder
      if (this.isNewPrice && !this.selectedIds.length) {
        this.fieldErrors.builders = this.$t("workPrices.buildersRequired");
        ok = false;
      }
      return ok;
    },
    createOrUpdatePrice() {
      if (this.isReadOnly) return;
      if (!this.validate()) {
        const msg =
          this.fieldErrors.builders ||
          this.$t("common.fixHighlightedFields");
        this.notifyError?.(msg);
        this.focusFirstInvalid();
        return;
      }

      const idToUpdate = this.$route.params.id;
      const url = idToUpdate ? `/api/workprice/${idToUpdate}/` : "/api/workprice/";
      const dataToSend = {
        name: String(this.newPrice.name).trim(),
        unit_price: this.newPrice.unit_price,
        builders: [...this.selectedIds],
        amounts: this.categoryAmountRows.map((row) => ({
          category_id: row.category_id,
          amount: toMoney(row.amount),
        })),
      };

      this.saving = true;
      axios[idToUpdate ? "put" : "post"](url, dataToSend)
        .then(() => {
          this.notifyToastSuccess?.(
            idToUpdate
              ? this.$t("workPrices.updated")
              : this.$t("workPrices.created")
          );
          this.$router.push("/work-prices");
        })
        .catch((error) => {
          console.error("Error saving price:", error);
          const data = error?.response?.data;
          let detail = this.$t("workPrices.saveError");
          if (data) {
            if (typeof data === "string") detail = data;
            else if (data.detail)
              detail = Array.isArray(data.detail)
                ? data.detail.join(" ")
                : String(data.detail);
            else if (data.non_field_errors)
              detail = [].concat(data.non_field_errors).join(" ");
            else {
              const parts = Object.entries(data).flatMap(([field, msgs]) => {
                const text = Array.isArray(msgs) ? msgs.join(", ") : String(msgs);
                return text ? [`${field}: ${text}`] : [];
              });
              if (parts.length) detail = parts.join(" ");
            }
          }
          this.notifyError?.(detail);
        })
        .finally(() => {
          this.saving = false;
        });
    },
  },
};
</script>

<style scoped>
.jr-form-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 0.75rem 1rem;
}

@media (min-width: 768px) {
  .jr-form-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (min-width: 1024px) {
  .jr-form-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}

.jr-workprice-form__money :deep(.p-inputnumber),
.jr-workprice-form__money :deep(.p-inputtext) {
  width: 100%;
}

.jr-workprice-form__builders-error {
  margin: 0 0 0.5rem;
  font-size: 0.8125rem;
  color: var(--color-jr-danger-text);
}

.jr-workprice-form__status {
  margin: 0.5rem 0;
  color: var(--color-jr-muted);
  font-size: 0.875rem;
}

.jr-workprice-form__toolbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 0.75rem;
}

.jr-workprice-form__search {
  flex: 1 1 14rem;
  min-width: 0;
  max-width: 24rem;
}

.jr-workprice-form__bulk {
  display: flex;
  flex-wrap: wrap;
  gap: 0.35rem;
}

.jr-assign-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 0.25rem 1rem;
  max-height: min(28rem, 55vh);
  overflow: auto;
  padding: 0.65rem 0.75rem;
  border: 1px solid var(--color-jr-border);
  border-radius: var(--radius-jr-panel);
  background: var(--color-jr-surface);
}

.jr-assign-grid--invalid {
  border-color: var(--color-jr-danger);
}

@media (min-width: 640px) {
  .jr-assign-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (min-width: 900px) {
  .jr-assign-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
}

@media (min-width: 1200px) {
  .jr-assign-grid {
    grid-template-columns: repeat(4, minmax(0, 1fr));
  }
}

.jr-assign-grid__item {
  min-width: 0;
}

/* Unlayered scoped rules beat Bootstrap `label { display }` over DS @layer. */
.jr-assign-grid :deep(.jr-checkbox) {
  display: inline-flex;
  align-items: flex-start;
  column-gap: 0.85rem;
  width: 100%;
  min-height: 2.25rem;
  text-align: left;
}

.jr-assign-grid :deep(.jr-checkbox .p-checkbox) {
  flex: 0 0 auto;
  margin-top: 0.15rem;
}

.jr-assign-grid :deep(.jr-checkbox__label) {
  margin-inline-start: 0.15rem;
  overflow-wrap: anywhere;
  line-height: 1.3;
}

.jr-workprice-form__actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  position: sticky;
  bottom: 0;
  z-index: 2;
  padding: 0.75rem 0 0.25rem;
  margin-top: 0.5rem;
  background: var(--color-jr-page);
  border-top: 1px solid var(--color-jr-border);
}
</style>
