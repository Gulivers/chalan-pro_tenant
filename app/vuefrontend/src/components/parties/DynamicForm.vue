<template>
  <component :is="pageWrapper" v-bind="pageWrapperProps">
    <JRPageHeader v-if="usePageChrome" :title="pageHeading">
      <template v-if="isViewMode && canEditFromView" #actions>
        <JRButton variant="primary" size="sm" @click="goToEdit">
          {{ editButtonLabel }}
        </JRButton>
      </template>
    </JRPageHeader>

    <div :class="panelClass">
      <p v-if="!schemaReady" class="jr-dynamic-form__loading" role="status">
        Loading form…
      </p>

      <form
        v-else
        class="jr-dynamic-form__form"
        @submit.prevent="handleSubmit"
        novalidate>
        <div
          v-if="formBanner"
          ref="formBannerRef"
          class="jr-form-banner"
          role="alert"
          tabindex="-1">
          {{ formBanner }}
        </div>

        <template
          v-for="section in formSections"
          :key="section.key || section.title">
          <Transition v-if="section.isPricing" name="jr-pricing-reveal">
            <JRSection
              v-if="isCustomerRole"
              :title="section.title"
              class="jr-dynamic-form__pricing-section">
              <Message
                v-if="!isViewMode && pricingGuidanceText"
                class="jr-dynamic-form__info"
                severity="info"
                :closable="false">
                {{ pricingGuidanceText }}
              </Message>

              <div class="jr-form-grid" :class="section.gridClass">
                <template v-for="key in section.fields" :key="key">
                  <template
                    v-if="internalSchema[key]?.type === 'sqft_by_job_type'">
                    <JRField
                      v-for="row in categorySqftRows"
                      :key="'sqft-' + row.category_id"
                      v-slot="{ describedby, invalid }"
                      :label="row.category_name"
                      :inputId="'dyn-sqft-' + row.category_id"
                      :hint="fieldHint('sqft_by_job_type')"
                      :error="
                        validationErrors['sqft_' + row.category_id] ||
                        validationErrors.amounts
                      "
                      class="jr-dynamic-form__money">
                      <InputNumber
                        v-model="row.amount"
                        :inputId="'dyn-sqft-' + row.category_id"
                        mode="decimal"
                        locale="en-US"
                        :min="0"
                        :minFractionDigits="2"
                        :maxFractionDigits="2"
                        :disabled="isDisabled"
                        :invalid="invalid"
                        :inputProps="
                          decimalInputProps(
                            describedby,
                            invalid,
                            isCustomerRole,
                          )
                        "
                        fluid
                        @update:modelValue="
                          (v) => onCategorySqftUpdate(row, v)
                        " />
                    </JRField>
                  </template>
                  <JRField
                    v-else-if="
                      internalSchema[key] &&
                      internalSchema[key].type !== 'boolean'
                    "
                    v-slot="{ describedby, invalid }"
                    :label="fieldLabel(key)"
                    :required="!!internalSchema[key].required"
                    :inputId="`dyn-${key}`"
                    :hint="fieldHint(key)"
                    :error="validationErrors[key]"
                    :class="fieldClass(key, section)">
                    <JRInput
                      v-if="
                        internalSchema[key].type === 'string' ||
                        internalSchema[key].type === 'text'
                      "
                      :inputId="`dyn-${key}`"
                      v-model="form[key]"
                      :disabled="isDisabled"
                      :invalid="invalid"
                      :required="!!internalSchema[key].required"
                      :ariaDescribedby="describedby" />

                    <InputNumber
                      v-else-if="isDecimalField(internalSchema[key], key)"
                      :inputId="`dyn-${key}`"
                      v-model="form[key]"
                      mode="decimal"
                      locale="en-US"
                      :min="0"
                      :minFractionDigits="2"
                      :maxFractionDigits="2"
                      :disabled="isDisabled"
                      :invalid="invalid"
                      :inputProps="
                        decimalInputProps(
                          describedby,
                          invalid,
                          isPricingAmountRequired(key),
                        )
                      "
                      fluid
                      @update:modelValue="(v) => onDecimalUpdate(key, v)" />

                    <JRTextarea
                      v-else-if="
                        internalSchema[key].type === 'textarea' ||
                        internalSchema[key].widget === 'textarea'
                      "
                      :inputId="`dyn-${key}`"
                      v-model="form[key]"
                      :rows="3"
                      :disabled="isDisabled"
                      :invalid="invalid"
                      :ariaDescribedby="describedby" />

                    <JRSelectAddon
                      v-else-if="isCatalogSelectField(key)"
                      :inputId="`dyn-${key}`"
                      v-model="form[key]"
                      :options="optionsMap[key] || []"
                      optionLabel="label"
                      optionValue="value"
                      :disabled="isDisabled"
                      :multiple="internalSchema[key].multiple || false"
                      filter
                      :placeholder="`Select ${fieldLabel(key)}`"
                      :showClear="true"
                      :invalid="invalid"
                      :required="!!internalSchema[key].required"
                      :ariaDescribedby="describedby"
                      :showAdd="true"
                      :showEdit="hasCatalogEditValue(key)"
                      :addDisabled="isDisabled || !canAddCatalog(key)"
                      :editDisabled="isDisabled || !canEditCatalog(key)"
                      :addLabel="catalogAddLabel(key)"
                      :editLabel="catalogEditLabel(key)"
                      @add="openCatalogDrawer(key, 'add')"
                      @edit="openCatalogDrawer(key, 'edit')" />

                    <JRSelect
                      v-else-if="internalSchema[key].type === 'select'"
                      :inputId="`dyn-${key}`"
                      v-model="form[key]"
                      :options="optionsMap[key] || []"
                      optionLabel="label"
                      optionValue="value"
                      :disabled="isDisabled"
                      :multiple="internalSchema[key].multiple || false"
                      filter
                      :placeholder="`Select ${fieldLabel(key)}`"
                      :showClear="true"
                      :invalid="invalid"
                      :required="!!internalSchema[key].required"
                      :ariaDescribedby="describedby" />
                  </JRField>
                </template>
              </div>
            </JRSection>
          </Transition>

          <JRSection v-else :title="section.title">
            <div class="jr-form-grid" :class="section.gridClass">
              <template v-for="key in section.fields" :key="key">
                <JRField
                  v-if="
                    internalSchema[key] &&
                    internalSchema[key].type !== 'boolean'
                  "
                  v-slot="{ describedby, invalid }"
                  :label="fieldLabel(key)"
                  :required="!!internalSchema[key].required"
                  :inputId="`dyn-${key}`"
                  :hint="fieldHint(key)"
                  :error="validationErrors[key]"
                  :class="fieldClass(key, section)">
                  <JRInput
                    v-if="
                      internalSchema[key].type === 'string' ||
                      internalSchema[key].type === 'text'
                    "
                    :inputId="`dyn-${key}`"
                    v-model="form[key]"
                    :disabled="isDisabled"
                    :invalid="invalid"
                    :required="!!internalSchema[key].required"
                    :ariaDescribedby="describedby" />

                  <InputNumber
                    v-else-if="isDecimalField(internalSchema[key], key)"
                    :inputId="`dyn-${key}`"
                    v-model="form[key]"
                    mode="decimal"
                    locale="en-US"
                    :min="0"
                    :minFractionDigits="2"
                    :maxFractionDigits="2"
                    :disabled="isDisabled"
                    :invalid="invalid"
                    :inputProps="
                      decimalInputProps(
                        describedby,
                        invalid,
                        isPricingAmountRequired(key),
                      )
                    "
                    fluid
                    @update:modelValue="(v) => onDecimalUpdate(key, v)" />

                  <JRTextarea
                    v-else-if="
                      internalSchema[key].type === 'textarea' ||
                      internalSchema[key].widget === 'textarea'
                    "
                    :inputId="`dyn-${key}`"
                    v-model="form[key]"
                    :rows="3"
                    :disabled="isDisabled"
                    :invalid="invalid"
                    :ariaDescribedby="describedby" />

                  <JRSelectAddon
                    v-else-if="isCatalogSelectField(key)"
                    :inputId="`dyn-${key}`"
                    v-model="form[key]"
                    :options="optionsMap[key] || []"
                    optionLabel="label"
                    optionValue="value"
                    :disabled="isDisabled"
                    :multiple="internalSchema[key].multiple || false"
                    filter
                    :placeholder="`Select ${fieldLabel(key)}`"
                    :showClear="true"
                    :invalid="invalid"
                    :required="!!internalSchema[key].required"
                    :ariaDescribedby="describedby"
                    :showAdd="true"
                    :showEdit="hasCatalogEditValue(key)"
                    :addDisabled="isDisabled || !canAddCatalog(key)"
                    :editDisabled="isDisabled || !canEditCatalog(key)"
                    :addLabel="catalogAddLabel(key)"
                    :editLabel="catalogEditLabel(key)"
                    @add="openCatalogDrawer(key, 'add')"
                    @edit="openCatalogDrawer(key, 'edit')" />

                  <JRSelect
                    v-else-if="internalSchema[key].type === 'select'"
                    :inputId="`dyn-${key}`"
                    v-model="form[key]"
                    :options="optionsMap[key] || []"
                    optionLabel="label"
                    optionValue="value"
                    :disabled="isDisabled"
                    :multiple="internalSchema[key].multiple || false"
                    filter
                    :placeholder="`Select ${fieldLabel(key)}`"
                    :showClear="true"
                    :invalid="invalid"
                    :required="!!internalSchema[key].required"
                    :ariaDescribedby="describedby" />
                </JRField>

                <JRField
                  v-else-if="
                    internalSchema[key] &&
                    internalSchema[key].type === 'boolean'
                  "
                  v-slot="{ describedby, invalid }"
                  :label="fieldLabel(key)"
                  :required="isPartyRoleField(key)"
                  :inputId="`dyn-${key}`"
                  :hint="fieldHint(key)"
                  :error="validationErrors[key]"
                  class="jr-dynamic-form__flag">
                  <JRCheckbox
                    :inputId="`dyn-${key}`"
                    v-model="form[key]"
                    :ariaLabel="fieldLabel(key)"
                    :invalid="invalid"
                    :ariaDescribedby="describedby"
                    :disabled="isDisabled"
                    @update:modelValue="onPartyRoleChange" />
                </JRField>
              </template>
            </div>
          </JRSection>
        </template>

        <div
          :class="[
            'jr-dynamic-form__actions',
            {
              'jr-dynamic-form__actions--sticky': usePageChrome || isModal,
            },
          ]">
          <template v-if="!isViewMode">
            <JRButton type="submit" variant="primary" :disabled="isDisabled">
              {{
                submitting
                  ? $t("common.savingEllipsis")
                  : isEditMode
                    ? $t("common.update")
                    : $t("common.save")
              }}
            </JRButton>
            <JRButton
              type="button"
              variant="secondary"
              :disabled="submitting"
              @click="cancelForm">
              {{ $t("common.cancel") }}
            </JRButton>
          </template>
          <JRButton
            v-else
            type="button"
            variant="secondary"
            :disabled="submitting"
            @click="cancelForm">
            {{ usePageChrome ? $t("common.backToList") : $t("common.back") }}
          </JRButton>
        </div>
      </form>
    </div>

    <JRDrawer
      class="jr-catalog-drawer"
      :visible="catalogDrawerVisible"
      :header="catalogDrawerHeader"
      position="right"
      @update:visible="onCatalogDrawerVisible">
      <PartyCatalogForm
        v-if="catalogDrawerVisible && catalogKind"
        :key="catalogFormKey"
        :kind="catalogKind"
        :object-id="catalogObjectId"
        @saved="onCatalogSaved"
        @cancel="closeCatalogDrawer" />
    </JRDrawer>
  </component>
</template>

<script>
import axios from "axios";
import InputNumber from "primevue/inputnumber";
import Message from "primevue/message";
import selectMixin from "@/helpers/useSelectOptions";
import PartyCatalogForm from "@/components/parties/PartyCatalogForm.vue";
import {
  JRPage,
  JRPageHeader,
  JRSection,
  JRField,
  JRInput,
  JRTextarea,
  JRCheckbox,
  JRSelect,
  JRSelectAddon,
  JRButton,
  JRDrawer,
} from "@ui";

/** Known money amount fields on Party/Builder (schema may still say string). */
const MONEY_FIELD_KEYS = new Set(["travel_price_amount"]);

/** Schema field → i18n key. Context-specific `name` resolved in fieldLabel(). */
const LABEL_OVERRIDE_KEYS = {
  sqft_by_job_type: "parties.fields.sqftByJobType",
  travel_price_amount: "parties.fields.travelAmount",
  rfc: "parties.fields.rfc",
  street: "parties.fields.street",
  floor_office: "parties.fields.floorOffice",
  city: "parties.fields.city",
  state: "parties.fields.state",
  zipcode: "parties.fields.zipcode",
  country: "parties.fields.country",
  phone: "parties.fields.phone",
  email: "parties.fields.email",
  types: "parties.fields.types",
  category: "parties.fields.category",
  default_price_type: "parties.fields.defaultPriceType",
  customer_rank: "parties.fields.isCustomer",
  supplier_rank: "parties.fields.isSupplier",
  is_active: "parties.fields.isActive",
  crews: "parties.fields.crews",
  builder: "parties.fields.builder",
  address: "parties.fields.address",
  latitude: "parties.fields.latitude",
  longitude: "parties.fields.longitude",
  // Job model in API; UI glossary → Community / Comunidad
  jobs: "parties.fields.jobs",
};

const HINT_OVERRIDE_KEYS = {
  name: "parties.hintNameUnique",
  crews: "parties.hintCrews",
  jobs: "parties.hintHouseModelCommunities",
};

const PARTY_ROLE_KEYS = ["customer_rank", "supplier_rank"];

const PRICING_AMOUNT_KEYS = ["travel_price_amount"];

/** Builder Pricing section fields — only shown when Is Customer is checked. */
const BUILDER_PRICING_UI_KEYS = new Set([
  "sqft_by_job_type",
  "travel_price_amount",
  "default_price_type",
  "trim_amount",
  "rough_amount",
]);

const CATALOG_FIELDS = {
  types: {
    kind: "type",
    addPerm: "apptransactions.add_partytype",
    changePerm: "apptransactions.change_partytype",
    addLabelKey: "parties.addPartyType",
    editLabelKey: "parties.editPartyType",
    addHeaderKey: "parties.addPartyTypeHeader",
    editHeaderKey: "parties.editPartyTypeHeader",
  },
  category: {
    kind: "category",
    addPerm: "apptransactions.add_partycategory",
    changePerm: "apptransactions.change_partycategory",
    addLabelKey: "parties.addPartyCategory",
    editLabelKey: "parties.editPartyCategory",
    addHeaderKey: "parties.addPartyCategoryHeader",
    editHeaderKey: "parties.editPartyCategoryHeader",
  },
};

function toMoney(value) {
  if (value === null || value === undefined || value === "") return 0.0;
  const n = Number(value);
  if (!Number.isFinite(n)) return 0.0;
  return Number(n.toFixed(2));
}

function normalizeSchema(schema) {
  const out = {};
  for (const [key, cfg] of Object.entries(schema || {})) {
    const next = { ...(cfg || {}) };
    if (
      MONEY_FIELD_KEYS.has(key) ||
      next.type === "number" ||
      next.type === "decimal" ||
      next.widget === "money"
    ) {
      next.type = "decimal";
    }
    // Labels localized in fieldLabel() via LABEL_OVERRIDE_KEYS
    out[key] = next;
  }
  return out;
}

export default {
  name: "DynamicForm",
  components: {
    InputNumber,
    Message,
    PartyCatalogForm,
    JRPage,
    JRPageHeader,
    JRSection,
    JRField,
    JRInput,
    JRTextarea,
    JRCheckbox,
    JRSelect,
    JRSelectAddon,
    JRButton,
    JRDrawer,
  },
  mixins: [selectMixin],
  props: {
    schema: Object,
    schemaEndpoint: String,
    apiEndpoint: { type: String, required: true },
    objectId: { type: [String, Number], default: null },
    formTitle: { type: String, default: "Form" },
    readOnly: { type: Boolean, default: false },
    redirectAfterSave: { type: String, default: null },
    isModal: { type: Boolean, default: false },
    /**
     * Optional section map for Operational forms.
     * [{ title, fields: string[], grid?: 'default'|'identity'|'pricing'|'address'|'contact'|'flags' }]
     */
    sections: {
      type: Array,
      default: null,
    },
    editRouteName: {
      type: String,
      default: null,
    },
  },
  emits: ["saved", "cancel"],
  data() {
    return {
      internalSchema: {},
      form: {},
      fields: [],
      submitting: false,
      categorySqftRows: [],
      categoriesLoading: false,
      validationErrors: {},
      formBanner: "",
      schemaReady: false,
      catalogDrawerVisible: false,
      catalogFieldKey: null,
      catalogMode: "add",
      catalogFormNonce: 0,
    };
  },
  computed: {
    usePageChrome() {
      return !this.isModal;
    },
    pageWrapper() {
      return this.usePageChrome ? "JRPage" : "div";
    },
    pageWrapperProps() {
      return this.usePageChrome ? {} : { class: "jr-embedded-form" };
    },
    panelClass() {
      const base = this.usePageChrome
        ? "jr-dynamic-form"
        : "jr-embedded-form__panel jr-dynamic-form";
      return this.isModal ? `${base} jr-dynamic-form--drawer` : base;
    },
    isViewMode() {
      if (this.isModal) return this.readOnly;
      return this.readOnly || this.$route?.query?.mode === "view";
    },
    isEditMode() {
      return !!this.objectId && !this.isViewMode;
    },
    isDisabled() {
      return this.isViewMode || this.submitting;
    },
    resolvedEditRoute() {
      if (this.editRouteName) return this.editRouteName;
      const name = this.$route?.name;
      if (typeof name === "string" && name.endsWith("-view")) {
        return name.replace(/-view$/, "-edit");
      }
      return null;
    },
    canEditFromView() {
      return (
        this.isViewMode &&
        !!this.objectId &&
        !!this.resolvedEditRoute &&
        !this.isModal
      );
    },
    cleanFormTitle() {
      return this.formTitle
        .replace(/^Create\s+/i, "")
        .replace(/^Edit\s+/i, "")
        .replace(/^View\s+/i, "")
        .trim();
    },
    pageHeading() {
      return this.formTitle || this.cleanFormTitle;
    },
    editButtonLabel() {
      const entity = this.cleanFormTitle || "record";
      return `Edit ${entity}`;
    },
    isCustomerRole() {
      return !!this.form?.customer_rank;
    },
    isSupplierOnly() {
      return !!this.form?.supplier_rank && !this.form?.customer_rank;
    },
    pricingAmountNames() {
      const cats = (this.categorySqftRows || [])
        .map((row) => String(row.category_name || "").trim())
        .filter(Boolean);
      const travel = this.$t("parties.fields.travelAmount");
      return cats.length ? [...cats, travel] : [travel];
    },
    pricingAmountNamesLabel() {
      return this.formatNameList(this.pricingAmountNames);
    },
    pricingGuidanceText() {
      // Contract Job Rates section: teach purpose (Job Price) + required amount rule.
      if (!this.hasBuilderPricingFields() || !this.isCustomerRole) return "";
      return this.$t("parties.pricingSectionHint", {
        names: this.pricingAmountNamesLabel,
      });
    },
    catalogKind() {
      return CATALOG_FIELDS[this.catalogFieldKey]?.kind || null;
    },
    catalogObjectId() {
      if (this.catalogMode !== "edit" || !this.catalogFieldKey) return null;
      return this.resolveCatalogEditId(this.catalogFieldKey);
    },
    catalogDrawerHeader() {
      const cfg = CATALOG_FIELDS[this.catalogFieldKey];
      if (!cfg) return "";
      const key =
        this.catalogMode === "edit" ? cfg.editHeaderKey : cfg.addHeaderKey;
      return key ? this.$t(key) : "";
    },
    catalogFormKey() {
      const id = this.catalogObjectId || "new";
      return `party-catalog-${this.catalogFieldKey}-${this.catalogMode}-${id}-${this.catalogFormNonce}`;
    },
    formSections() {
      const keys = Object.keys(this.internalSchema || {});
      if (!keys.length) return [];

      const gridClassFor = (grid) => {
        switch (grid) {
          case "identity":
            return "jr-form-grid--identity";
          case "pricing":
            return "jr-form-grid--pricing";
          case "address":
            return "jr-form-grid--address";
          case "contact":
            return "jr-form-grid--contact";
          case "flags":
            return "jr-form-grid--flags";
          default:
            return "jr-form-grid--default";
        }
      };

      if (Array.isArray(this.sections) && this.sections.length) {
        const used = new Set();
        const mapped = this.sections
          .map((section) => {
            const fields = (section.fields || []).filter((key) => {
              if (!this.internalSchema[key]) return false;
              used.add(key);
              return true;
            });
            if (!fields.length) return null;
            const grid = section.grid || "default";
            const isPricing =
              grid === "pricing" ||
              fields.some((key) => this.isBuilderPricingUiField(key));
            return {
              key: section.titleKey || section.title || grid,
              title: section.titleKey
                ? this.$t(section.titleKey)
                : section.title || this.$t("common.sectionDetails"),
              fields,
              gridClass: gridClassFor(grid),
              isPricing,
            };
          })
          .filter(Boolean);

        const leftover = keys.filter((key) => !used.has(key));
        if (leftover.length) {
          mapped.push({
            title: this.$t("parties.sectionOther"),
            fields: leftover,
            gridClass: gridClassFor("default"),
          });
        }
        return mapped;
      }

      return [
        {
          title: this.isModal ? "" : this.$t("common.sectionDetails"),
          fields: keys,
          gridClass: gridClassFor("default"),
        },
      ];
    },
  },
  watch: {
    objectId: {
      immediate: true,
      async handler() {
        if (this.internalSchema && Object.keys(this.internalSchema).length) {
          await this.loadRecord();
        }
      },
    },
  },
  async created() {
    try {
      if (this.schema && Object.keys(this.schema).length) {
        this.internalSchema = normalizeSchema(this.schema);
      } else if (this.schemaEndpoint) {
        const response = await axios.get(this.schemaEndpoint);
        this.internalSchema = normalizeSchema(response.data || {});
      }

      this.fields = Object.keys(this.internalSchema);

      await this.loadOptionsForSchema(this.internalSchema);
      await this.loadRecord();
      this.schemaReady = Object.keys(this.internalSchema).length > 0;
    } catch (err) {
      console.error("Error initializing schema:", err);
      this.schemaReady = false;
      this.notifyToastError?.(this.$t("common.initSchemaError"));
    }
  },
  methods: {
    fieldLabel(key) {
      if (key === "name") {
        if (this.internalSchema.jobs) {
          return this.$t("parties.fields.houseModelName");
        }
        if (this.internalSchema.builder || this.internalSchema.crews) {
          return this.$t("parties.fields.communityName");
        }
        if (
          this.internalSchema.customer_rank ||
          this.internalSchema.supplier_rank ||
          this.internalSchema.sqft_by_job_type
        ) {
          return this.$t("parties.fields.partyName");
        }
        return this.$t("parties.fields.name");
      }
      const overrideKey = LABEL_OVERRIDE_KEYS[key];
      if (overrideKey) return this.$t(overrideKey);
      return this.internalSchema[key]?.label || key;
    },
    fieldHint(key) {
      if (this.isViewMode) return "";
      if (this.isPartyRoleField(key)) {
        return this.$t("parties.roleRequired");
      }
      // Pricing rule is taught by the section Message (not per SqFt field).
      if (key === "sqft_by_job_type") {
        return "";
      }
      if (key === "travel_price_amount" && this.hasBuilderPricingFields()) {
        if (this.isCustomerRole) {
          return this.$t("parties.pricingAmountRequired", {
            names: this.pricingAmountNamesLabel,
          });
        }
        if (this.isSupplierOnly) {
          return this.$t("parties.pricingOptionalSupplier");
        }
      }
      const hintKey = HINT_OVERRIDE_KEYS[key];
      return hintKey ? this.$t(hintKey) : "";
    },
    isPartyRoleField(key) {
      return this.hasPartyRoleFields() && PARTY_ROLE_KEYS.includes(key);
    },
    isCatalogSelectField(key) {
      return (
        !!CATALOG_FIELDS[key] && this.internalSchema[key]?.type === "select"
      );
    },
    hasCatalogEditValue(key) {
      return this.resolveCatalogEditId(key) != null;
    },
    canAddCatalog(key) {
      const perm = CATALOG_FIELDS[key]?.addPerm;
      return !!perm && !!this.hasPermission?.(perm);
    },
    canEditCatalog(key) {
      const perm = CATALOG_FIELDS[key]?.changePerm;
      return !!perm && !!this.hasPermission?.(perm);
    },
    catalogAddLabel(key) {
      const k = CATALOG_FIELDS[key]?.addLabelKey;
      return k ? this.$t(k) : this.$t("common.open");
    },
    catalogEditLabel(key) {
      const k = CATALOG_FIELDS[key]?.editLabelKey;
      return k ? this.$t(k) : this.$t("common.edit");
    },
    resolveCatalogEditId(key) {
      const value = this.form?.[key];
      if (Array.isArray(value)) {
        if (!value.length) return null;
        const last = value[value.length - 1];
        return last && typeof last === "object"
          ? (last.id ?? last.value ?? null)
          : last;
      }
      if (value && typeof value === "object") {
        return value.id ?? value.value ?? null;
      }
      if (value === null || value === undefined || value === "") return null;
      return value;
    },
    openCatalogDrawer(key, mode) {
      if (!CATALOG_FIELDS[key]) return;
      if (mode === "edit" && this.resolveCatalogEditId(key) == null) return;
      this.catalogFieldKey = key;
      this.catalogMode = mode;
      this.catalogFormNonce += 1;
      this.catalogDrawerVisible = true;
    },
    closeCatalogDrawer() {
      this.catalogDrawerVisible = false;
    },
    onCatalogDrawerVisible(visible) {
      this.catalogDrawerVisible = visible;
      if (!visible) {
        this.catalogFieldKey = null;
        this.catalogMode = "add";
      }
    },
    async onCatalogSaved(saved) {
      const key = this.catalogFieldKey;
      this.closeCatalogDrawer();
      if (!key || !saved?.id) return;

      const savedName = saved.name || `#${saved.id}`;
      const savedBuilder = (
        saved.builder_name ||
        saved.builder?.name ||
        ""
      ).trim();
      const option = {
        value: saved.id,
        label:
          key === "jobs" && savedBuilder
            ? `${savedName} — ${savedBuilder}`
            : savedName,
      };
      const current = Array.isArray(this.optionsMap[key])
        ? [...this.optionsMap[key]]
        : [];
      const idx = current.findIndex((opt) => opt.value === saved.id);
      if (idx >= 0) {
        current.splice(idx, 1, option);
      } else {
        current.push(option);
      }
      current.sort((a, b) =>
        String(a.label || "").localeCompare(String(b.label || "")),
      );
      this.optionsMap = { ...this.optionsMap, [key]: current };

      if (this.internalSchema[key]?.multiple) {
        const selected = Array.isArray(this.form[key])
          ? [...this.form[key]]
          : [];
        if (!selected.map(String).includes(String(saved.id))) {
          selected.push(saved.id);
        }
        this.form = { ...this.form, [key]: selected };
      } else {
        this.form = { ...this.form, [key]: saved.id };
      }
    },
    fieldClass(key, section) {
      if (section.gridClass?.includes("address") && key === "street") {
        return "jr-form-grid__full";
      }
      if (key === "crews" && this.internalSchema[key]?.multiple) {
        return "jr-form-grid__full";
      }
      if (key === "types" && this.internalSchema[key]?.multiple) {
        return "jr-form-grid__full";
      }
      return undefined;
    },
    isPricingAmountRequired(key) {
      return (
        PRICING_AMOUNT_KEYS.includes(key) &&
        this.hasBuilderPricingFields() &&
        this.isCustomerRole
      );
    },
    isDecimalField(config, key) {
      return (
        config?.type === "decimal" ||
        config?.widget === "money" ||
        MONEY_FIELD_KEYS.has(key)
      );
    },
    decimalInputProps(describedby, invalid, required) {
      const props = {};
      if (describedby) props["aria-describedby"] = describedby;
      if (invalid) props["aria-invalid"] = "true";
      if (required) props["aria-required"] = "true";
      return Object.keys(props).length ? props : undefined;
    },
    onDecimalUpdate(key, value) {
      this.form[key] = toMoney(value);
    },
    onCategorySqftUpdate(row, value) {
      row.amount = toMoney(value);
      if (this.validationErrors.amounts) {
        const next = { ...this.validationErrors };
        delete next.amounts;
        this.validationErrors = next;
      }
    },
    async loadCategorySqftRows(existingAmounts) {
      if (!this.internalSchema?.sqft_by_job_type) {
        this.categorySqftRows = [];
        return;
      }
      this.categoriesLoading = true;
      try {
        const { data } = await axios.get("/api/categories/", {
          params: { ordering: "name", page_size: 500 },
        });
        const list = Array.isArray(data) ? data : data?.results || [];
        const byCat = {};
        (existingAmounts || []).forEach((a) => {
          if (a && a.category_id != null) {
            byCat[a.category_id] = toMoney(a.amount);
          }
        });
        this.categorySqftRows = list
          .filter((c) => c && c.id != null)
          .map((c) => ({
            category_id: c.id,
            category_name: c.name || String(c.id),
            amount: byCat[c.id] != null ? byCat[c.id] : 0,
          }));
      } catch (e) {
        console.error("Error loading categories for SqFt pricing:", e);
        this.categorySqftRows = [];
      } finally {
        this.categoriesLoading = false;
      }
    },
    _emptySelectDefault(config) {
      return config?.multiple ? [] : "";
    },

    _normalizeSelectValue(value) {
      if (Array.isArray(value)) {
        return value.map((item) =>
          item && typeof item === "object"
            ? (item.id ?? item.value ?? item)
            : item,
        );
      }
      if (value && typeof value === "object") {
        return value.id ?? value.value ?? "";
      }
      return value;
    },

    async loadRecord() {
      if (!this.internalSchema || !Object.keys(this.internalSchema).length)
        return;
      try {
        if (this.objectId) {
          const res = await axios.get(`${this.apiEndpoint}${this.objectId}/`);
          const data = { ...(res.data || {}) };
          for (const key of this.fields) {
            const cfg = this.internalSchema[key] || {};
            if (this.isDecimalField(cfg, key)) {
              data[key] = toMoney(data[key]);
            }
            if (cfg.type === "boolean") {
              // customer_rank / supplier_rank may arrive as ints from API
              if (key === "customer_rank" || key === "supplier_rank") {
                data[key] = Number(data[key]) > 0;
              } else {
                data[key] = !!data[key];
              }
            }
          }
          this.form = data;
          await this.loadCategorySqftRows(data.amounts || []);
        } else {
          this.form = Object.fromEntries(
            this.fields.map((f) => {
              const cfg = this.internalSchema[f] || {};
              const type = cfg.type;
              const def = cfg.default;
              if (def !== undefined) return [f, def];
              if (type === "boolean") return [f, f === "is_active"];
              if (type === "select") return [f, this._emptySelectDefault(cfg)];
              if (type === "sqft_by_job_type") return [f, null];
              if (this.isDecimalField(cfg, f)) return [f, 0.0];
              return [f, ""];
            }),
          );
          await this.loadCategorySqftRows([]);
        }
      } catch (err) {
        console.error("Error loading record:", err);
        this.notifyToastError?.(this.$t("common.loadRecordError"));
      }
    },

    _buildCleanPayload() {
      const cleaned = { ...this.form };

      for (const key of this.fields) {
        const cfg = this.internalSchema[key] || {};

        if (
          ["string", "text"].includes(cfg.type) ||
          cfg.type === "textarea" ||
          cfg.widget === "textarea"
        ) {
          cleaned[key] = (cleaned[key] ?? "").toString().trim();
        }

        if (this.isDecimalField(cfg, key)) {
          cleaned[key] = toMoney(cleaned[key]);
        }

        if (cfg.type === "boolean") {
          if (key === "customer_rank" || key === "supplier_rank") {
            cleaned[key] = cleaned[key] ? 1 : 0;
          } else {
            cleaned[key] = !!cleaned[key];
          }
        }

        if (cfg.type === "select" && cfg.optionsEndpoint) {
          cleaned[key] = this._normalizeSelectValue(cleaned[key]);
        }
      }

      // SqFt-by-Job-Type is not a scalar form field; send nested amounts.
      delete cleaned.sqft_by_job_type;
      delete cleaned.amounts;
      delete cleaned.amount_by_category;
      if (this.internalSchema?.sqft_by_job_type) {
        cleaned.amounts = this.categorySqftRows.map((row) => ({
          category_id: row.category_id,
          amount: toMoney(row.amount),
        }));
      }
      return cleaned;
    },

    hasBuilderPricingFields() {
      return (
        !!this.internalSchema?.sqft_by_job_type ||
        PRICING_AMOUNT_KEYS.every((key) => this.internalSchema[key])
      );
    },

    isBuilderPricingUiField(key) {
      return this.hasBuilderPricingFields() && BUILDER_PRICING_UI_KEYS.has(key);
    },

    formatNameList(names) {
      const list = (names || []).filter(Boolean);
      if (!list.length) return "";
      if (list.length === 1) return list[0];
      if (list.length === 2) {
        return this.$t("parties.listOrTwo", { a: list[0], b: list[1] });
      }
      return this.$t("parties.listOrMany", {
        head: list.slice(0, -1).join(", "),
        last: list[list.length - 1],
      });
    },

    validatePricingAmounts() {
      if (!this.hasBuilderPricingFields()) return true;
      // Supplier-only (or no customer role): amounts may stay at 0.
      if (!this.form.customer_rank) return true;

      const hasPositiveTravel = PRICING_AMOUNT_KEYS.some(
        (key) => toMoney(this.form[key]) > 0,
      );
      const hasPositiveSqft = this.categorySqftRows.some(
        (row) => toMoney(row.amount) > 0,
      );
      if (hasPositiveTravel || hasPositiveSqft) return true;

      const message = this.$t("parties.pricingEnterAmount", {
        names: this.pricingAmountNamesLabel,
      });
      if (this.internalSchema?.sqft_by_job_type) {
        this.validationErrors.amounts = message;
      }
      PRICING_AMOUNT_KEYS.forEach((key) => {
        this.validationErrors[key] = message;
      });
      return false;
    },

    hasPartyRoleFields() {
      return PARTY_ROLE_KEYS.every((key) => this.internalSchema[key]);
    },

    validatePartyRoles() {
      if (!this.hasPartyRoleFields()) return true;

      if (this.form.customer_rank || this.form.supplier_rank) return true;

      const message = this.$t("parties.roleRequired");
      PARTY_ROLE_KEYS.forEach((key) => {
        this.validationErrors[key] = message;
      });
      return false;
    },

    onPartyRoleChange() {
      if (!this.hasPartyRoleFields()) return;

      const next = { ...this.validationErrors };
      let changed = false;

      if (this.form.customer_rank || this.form.supplier_rank) {
        PARTY_ROLE_KEYS.forEach((key) => {
          if (next[key]) {
            delete next[key];
            changed = true;
          }
        });
      }

      // Clearing customer removes pricing requirement errors.
      if (!this.form.customer_rank) {
        PRICING_AMOUNT_KEYS.forEach((key) => {
          if (next[key]) {
            delete next[key];
            changed = true;
          }
        });
        if (next.amounts) {
          delete next.amounts;
          changed = true;
        }
      }

      if (changed) {
        this.validationErrors = next;
        if (this.formBanner) {
          this.formBanner = "";
        }
      }
    },

    _mapUniqueConstraintDetail(message) {
      const fieldErrors = {};
      const lower = String(message || "").toLowerCase();

      if (
        lower.includes("pkey") ||
        lower.includes("primary key") ||
        lower.includes("sequence")
      ) {
        return fieldErrors;
      }

      if (lower.includes("rfc") && this.internalSchema.rfc) {
        fieldErrors.rfc = this.$t("parties.rfcExists");
      }
      if (
        (lower.includes("name") ||
          lower.includes("uniq_builder_name") ||
          (lower.includes("unique") && !fieldErrors.rfc)) &&
        this.internalSchema.name
      ) {
        fieldErrors.name = this.$t("parties.nameExists");
      }

      return fieldErrors;
    },

    validateForm() {
      this.validationErrors = {};
      this.formBanner = "";
      let hasErrors = false;

      for (const [key, config] of Object.entries(this.internalSchema)) {
        // Handled by categorySqftRows + validatePricingAmounts (not a scalar).
        if (config.type === "sqft_by_job_type") continue;

        const value = this.form[key];
        const label = this.fieldLabel(key);

        const isEmpty =
          value === null ||
          value === undefined ||
          value === "" ||
          (typeof value === "string" && value.trim() === "") ||
          (Array.isArray(value) && value.length === 0);

        if (config.required && isEmpty) {
          this.validationErrors[key] = this.$t("parties.fieldRequired", {
            label,
          });
          hasErrors = true;
          continue;
        }

        if (value && typeof value === "string") {
          const trimmedValue = value.trim();

          if (
            key === "name" &&
            trimmedValue.length > 0 &&
            trimmedValue.length < 2
          ) {
            this.validationErrors[key] = this.$t("parties.min2Chars");
            hasErrors = true;
          }

          if (key === "email" && trimmedValue.length > 0) {
            const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
            if (!emailRegex.test(trimmedValue)) {
              this.validationErrors[key] = this.$t("parties.invalidEmail");
              hasErrors = true;
            }
          }

          if (key === "rfc" && trimmedValue.length > 50) {
            this.validationErrors[key] = this.$t("parties.max50Chars");
            hasErrors = true;
          }
        }
      }

      if (!hasErrors && !this.validatePricingAmounts()) {
        hasErrors = true;
      }

      if (!hasErrors && !this.validatePartyRoles()) {
        hasErrors = true;
      }

      if (hasErrors) {
        this.formBanner = this.$t("parties.fixBeforeSave");
        this.$nextTick(() => {
          this.$refs.formBannerRef?.focus?.();
        });
      }

      return !hasErrors;
    },

    async _findDuplicateRecord(params) {
      const response = await axios.get(
        `${this.apiEndpoint}?${params.toString()}`,
      );
      const rows = Array.isArray(response.data)
        ? response.data
        : response.data?.results || [];
      return rows[0] || null;
    },

    async validateUniqueness() {
      const name = this.form.name?.trim();
      const rfc = this.form.rfc?.trim();

      if (!name && !rfc) return true;

      try {
        const errors = [];

        if (name) {
          const params = new URLSearchParams({ name });
          if (this.objectId) params.append("exclude_id", this.objectId);
          const duplicate = await this._findDuplicateRecord(params);
          if (
            duplicate &&
            duplicate.name?.toLowerCase() === name.toLowerCase()
          ) {
            const message = this.$t("parties.nameExists");
            errors.push(message);
            this.validationErrors = {
              ...this.validationErrors,
              name: message,
            };
          }
        }

        if (rfc) {
          const params = new URLSearchParams({ rfc });
          if (this.objectId) params.append("exclude_id", this.objectId);
          const duplicate = await this._findDuplicateRecord(params);
          if (duplicate && duplicate.rfc === rfc) {
            const message = this.$t("parties.rfcExists");
            errors.push(message);
            this.validationErrors = {
              ...this.validationErrors,
              rfc: message,
            };
          }
        }

        if (errors.length > 0) {
          this.formBanner = errors.join(" ");
          this.notifyToastError?.(errors.join(" "));
          return false;
        }

        return true;
      } catch (error) {
        console.error("Error validating uniqueness:", error);
        return true;
      }
    },

    async handleSubmit() {
      if (this.isViewMode) return;

      if (!this.validateForm()) {
        return;
      }

      if (!(await this.validateUniqueness())) {
        return;
      }

      this.submitting = true;
      this.formBanner = "";

      const payload = this._buildCleanPayload();
      const url = this.objectId
        ? `${this.apiEndpoint}${this.objectId}/`
        : this.apiEndpoint;
      const method = this.objectId ? "put" : "post";

      try {
        const response = await axios[method](url, payload);

        this.notifyToastSuccess?.(
          this.objectId
            ? this.$t("common.recordUpdated")
            : this.$t("common.recordCreated"),
        );

        if (this.redirectAfterSave) {
          if (this.redirectAfterSave.startsWith("/")) {
            this.$router.push(this.redirectAfterSave);
          } else {
            this.$router.push({ name: this.redirectAfterSave });
          }
        } else {
          this.$emit("saved", response.data);
        }
      } catch (error) {
        console.error("Save error:", error);
        const { status, data } = error?.response || {};

        if (status === 400 && data) {
          const fieldErrors = {};
          const messages = [];

          for (const [field, msgs] of Object.entries(data)) {
            const message = Array.isArray(msgs)
              ? msgs.map(String).join(", ")
              : String(msgs);

            if (field === "detail" || field === "non_field_errors") {
              Object.assign(
                fieldErrors,
                this._mapUniqueConstraintDetail(message),
              );
              continue;
            }

            if (this.internalSchema[field]) {
              fieldErrors[field] = message;
              messages.push(`${this.fieldLabel(field)}: ${message}`);
            } else {
              messages.push(`${field}: ${message}`);
            }
          }

          this.validationErrors = {
            ...this.validationErrors,
            ...fieldErrors,
          };
          const banner =
            messages.filter(Boolean).join(" ") ||
            fieldErrors.name ||
            fieldErrors.rfc ||
            fieldErrors.customer_rank ||
            this.$t("common.validationErrorsGeneric");
          this.formBanner = banner;
          this.notifyToastError?.(banner);
        } else if (status === 403) {
          this.formBanner = this.$t("common.permissionDenied");
          this.notifyToastError?.(this.$t("common.permissionDenied"));
        } else {
          const errorMessage =
            data?.detail || data?.message || this.$t("common.saveRecordError");
          this.formBanner = errorMessage;
          this.notifyToastError?.(errorMessage);
        }
      } finally {
        this.submitting = false;
      }
    },

    goToEdit() {
      if (!this.objectId || !this.resolvedEditRoute) return;
      this.$router.push({
        name: this.resolvedEditRoute,
        params: { id: this.objectId },
      });
    },

    cancelForm() {
      if (this.isModal) {
        this.$emit("cancel");
      } else if (this.redirectAfterSave) {
        if (this.redirectAfterSave.startsWith("/")) {
          this.$router.push(this.redirectAfterSave);
        } else {
          this.$router.push({ name: this.redirectAfterSave });
        }
      } else if (this.$router && this.$route.name) {
        this.$router.back();
      } else {
        this.$emit("cancel");
      }
    },
  },
};
</script>

<style scoped>
.jr-dynamic-form {
  width: 100%;
  min-width: 0;
  max-width: 100%;
}

.jr-dynamic-form__form {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.jr-form-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 1rem;
}

.jr-form-grid__full {
  grid-column: 1 / -1;
}

@media (min-width: 768px) {
  .jr-form-grid--default,
  .jr-form-grid--identity,
  .jr-form-grid--pricing,
  .jr-form-grid--address,
  .jr-form-grid--contact {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .jr-form-grid--flags {
    grid-template-columns: repeat(3, max-content);
    column-gap: 1.5rem;
  }
}

@media (min-width: 1024px) {
  .jr-form-grid--default,
  .jr-form-grid--identity,
  .jr-form-grid--pricing,
  .jr-form-grid--address {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }

  .jr-form-grid--contact {
    grid-template-columns: repeat(2, minmax(0, 1fr));
    max-width: 40rem;
  }

  .jr-form-grid--flags {
    grid-template-columns: repeat(3, max-content);
    column-gap: 2rem;
  }
}

.jr-dynamic-form__info {
  margin: 0 0 1rem;
}

/* Pricing section reveal when Is Customer is checked */
.jr-pricing-reveal-enter-active,
.jr-pricing-reveal-leave-active {
  transition:
    opacity 0.75s ease,
    transform 0.75s ease;
  transform-origin: top center;
}

.jr-pricing-reveal-enter-from,
.jr-pricing-reveal-leave-to {
  opacity: 0;
  transform: translateY(-0.75rem);
}

.jr-pricing-reveal-enter-to,
.jr-pricing-reveal-leave-from {
  opacity: 1;
  transform: translateY(0);
}

@media (prefers-reduced-motion: reduce) {
  .jr-pricing-reveal-enter-active,
  .jr-pricing-reveal-leave-active {
    transition: none;
  }
}

.jr-dynamic-form--drawer .jr-form-grid {
  gap: 0.85rem;
}

.jr-dynamic-form--drawer .jr-form-grid,
.jr-dynamic-form--drawer .jr-form-grid--default,
.jr-dynamic-form--drawer .jr-form-grid--identity,
.jr-dynamic-form--drawer .jr-form-grid--pricing,
.jr-dynamic-form--drawer .jr-form-grid--address,
.jr-dynamic-form--drawer .jr-form-grid--contact,
.jr-dynamic-form--drawer .jr-form-grid--flags {
  grid-template-columns: minmax(0, 1fr);
}

.jr-dynamic-form--drawer .jr-form-grid__full {
  grid-column: auto;
}

.jr-dynamic-form--drawer .jr-form-grid--contact {
  max-width: none;
}

.jr-dynamic-form--drawer .jr-form-grid--flags {
  justify-items: start;
}

.jr-dynamic-form__flag :deep(.jr-checkbox) {
  min-height: 2.5rem;
}

.jr-form-banner {
  margin: 0 0 1rem;
  padding: 0.75rem 1rem;
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--color-jr-danger-text);
  background: var(--color-jr-danger-subtle);
  border: 1px solid var(--color-jr-border);
  border-radius: var(--radius-jr-panel);
}

.jr-form-banner:focus {
  outline: 2px solid var(--color-jr-primary);
  outline-offset: 2px;
}

.jr-dynamic-form__actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem;
  margin-top: 0.25rem;
}

.jr-dynamic-form__actions--sticky {
  position: sticky;
  bottom: 0;
  z-index: 2;
  padding: 0.75rem 0 0.25rem;
  margin-top: 0.5rem;
  background: var(--color-jr-page, #f3f4f6);
  border-top: 1px solid var(--color-jr-border, #e5e7eb);
}

.jr-embedded-form .jr-dynamic-form__actions--sticky {
  background: var(--color-jr-surface, #fff);
  padding-bottom: calc(0.25rem + env(safe-area-inset-bottom, 0px));
}

.jr-dynamic-form__loading {
  margin: 0;
  padding: 1rem 0;
  font-size: 0.875rem;
  color: var(--color-jr-muted);
}

.jr-dynamic-form :deep(.jr-checkbox) {
  column-gap: 0.85rem;
  align-items: center;
}

.jr-dynamic-form :deep(.p-inputnumber),
.jr-dynamic-form :deep(.p-inputnumber .p-inputtext) {
  width: 100%;
}
</style>
