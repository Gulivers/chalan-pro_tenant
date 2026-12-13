<template>
  <JRPage>
    <JRPageHeader :title="$t('stockUrgency.title')" />

    <Message class="jr-stock-urgency__info" severity="info" :closable="false">
      {{ $t("stockUrgency.sortHint") }}
    </Message>

    <JRToolbar>
      <template #start>
        <div class="jr-stock-urgency__search">
          <label class="jr-sr-only" for="stock-urgency-search">
            {{ $t("stockUrgency.search") }}
          </label>
          <JRInput
            inputId="stock-urgency-search"
            v-model="search"
            type="search"
            :placeholder="$t('stockUrgency.searchPlaceholder')"
            autocomplete="off"
            :spellcheck="false"
            enterkeyhint="search" />
        </div>
      </template>

      <template #stats>
        <div class="jr-stock-urgency__stats" aria-live="polite">
          <JRBadge
            :value="$t('common.badgeTotal', { count: stats.total })"
            severity="secondary" />
          <JRBadge
            :value="$t('stockUrgency.badgeCritical', { count: stats.critical })"
            :severity="stats.critical > 0 ? 'danger' : 'secondary'" />
          <JRBadge
            :value="$t('stockUrgency.badgeOut', { count: stats.out })"
            :severity="stats.out > 0 ? 'danger' : 'secondary'" />
          <JRBadge
            :value="$t('stockUrgency.badgeLow', { count: stats.low })"
            :severity="stats.low > 0 ? 'warn' : 'secondary'" />
          <JRBadge
            v-if="!isMobile"
            :value="$t('stockUrgency.badgeHealthy', { count: stats.healthy })"
            :severity="stats.healthy > 0 ? 'success' : 'secondary'" />
        </div>
      </template>

      <template #actions>
        <JRSelect
          v-if="!isMobile"
          class="jr-stock-urgency__entries"
          inputId="stock-urgency-per-page"
          :ariaLabel="$t('common.entriesPerPage')"
          v-model="perPage"
          :options="pageOptions"
          optionLabel="label"
          optionValue="value" />
        <JRButton type="button" variant="ghost" size="sm" @click="refresh">
          {{ $t("common.refresh") }}
        </JRButton>
      </template>
    </JRToolbar>

    <div class="jr-stock-urgency__filters" role="group" :aria-label="$t('stockUrgency.title')">
      <JRField
        :label="$t('stockUrgency.filterWarehouse')"
        inputId="stock-urgency-warehouse">
        <JRSelect
          inputId="stock-urgency-warehouse"
          v-model="warehouseId"
          :options="warehouseOptions"
          optionLabel="label"
          optionValue="value"
          filter
          showClear
          :placeholder="$t('stockUrgency.allWarehouses')" />
      </JRField>
      <JRField
        :label="$t('stockUrgency.filterCategory')"
        inputId="stock-urgency-category">
        <JRSelect
          inputId="stock-urgency-category"
          v-model="categoryId"
          :options="categoryOptions"
          optionLabel="label"
          optionValue="value"
          filter
          showClear
          :placeholder="$t('stockUrgency.allCategories')" />
      </JRField>
      <JRField
        :label="$t('stockUrgency.filterBrand')"
        inputId="stock-urgency-brand">
        <JRSelect
          inputId="stock-urgency-brand"
          v-model="brandId"
          :options="brandOptions"
          optionLabel="label"
          optionValue="value"
          filter
          showClear
          :placeholder="$t('stockUrgency.allBrands')" />
      </JRField>
      <JRField
        :label="$t('stockUrgency.filterStatus')"
        inputId="stock-urgency-status">
        <JRSelect
          inputId="stock-urgency-status"
          v-model="statusFilter"
          :options="statusOptions"
          optionLabel="label"
          optionValue="value"
          showClear
          :placeholder="$t('stockUrgency.allStatuses')" />
      </JRField>
      <JRField
        :label="$t('stockUrgency.attentionOnly')"
        inputId="stock-urgency-attention"
        :hint="$t('stockUrgency.attentionHint')"
        class="jr-stock-urgency__attention">
        <JRCheckbox
          inputId="stock-urgency-attention"
          v-model="attentionOnly"
          :ariaLabel="$t('stockUrgency.attentionOnly')" />
      </JRField>
      <div class="jr-stock-urgency__filter-actions">
        <JRButton
          type="button"
          variant="secondary"
          size="sm"
          :disabled="!hasFilters"
          @click="clearFilters">
          {{ $t("stockUrgency.clearFilters") }}
        </JRButton>
        <JRButton
          type="button"
          variant="secondary"
          size="sm"
          :disabled="exporting || loading"
          :aria-busy="exporting ? 'true' : 'false'"
          @click="downloadExcel">
          <img
            src="@/assets/img/microsoft-excel-icon.svg"
            alt=""
            width="16"
            height="16"
            class="jr-stock-urgency__excel-icon" />
          {{ $t("stockUrgency.downloadExcel") }}
        </JRButton>
      </div>
    </div>

    <ProductImagesDrawer
      :visible="galleryVisible"
      :header="galleryHeader"
      :product-id="selectedProductId"
      @update:visible="onGalleryVisible"
      @changed="onGalleryImagesChanged" />

    <!-- Phone scan list -->
    <div
      v-if="isMobile"
      class="jr-stock-urgency__mobile"
      :aria-busy="loading ? 'true' : 'false'">
      <JREmptyState
        v-if="!loading && !items.length"
        :title="emptyTitle"
        :description="emptyDescription">
        <JRButton
          v-if="loadError"
          type="button"
          variant="ghost"
          size="sm"
          @click="refresh">
          {{ $t("common.refresh") }}
        </JRButton>
        <JRButton
          v-else-if="hasFilters"
          type="button"
          variant="ghost"
          size="sm"
          @click="clearFilters">
          {{ $t("stockUrgency.clearFilters") }}
        </JRButton>
      </JREmptyState>
      <ul v-else class="jr-stock-urgency__rows">
        <li v-for="item in items" :key="item.id" class="jr-stock-urgency__row">
          <div class="jr-stock-urgency__row-main">
            <div class="jr-product-cell">
              <button
                type="button"
                class="jr-product-cell__thumb"
                :aria-label="$t('products.viewImages')"
                @click="openImageGallery(item.id)">
                <img
                  v-if="productImageSrc(item)"
                  :key="productImageKey(item)"
                  :src="productImageSrc(item)"
                  alt=""
                  class="jr-product-cell__img"
                  width="44"
                  height="44"
                  loading="lazy"
                  decoding="async"
                  @error="onProductImageError(item)" />
                <span v-else class="jr-product-cell__ph" aria-hidden="true" />
              </button>
              <span class="jr-product-cell__text">
                <router-link
                  v-if="canViewProduct"
                  class="jr-product-cell__name jr-product-cell__name--link"
                  :to="productViewTo(item.id)">
                  {{ item.name }}
                </router-link>
                <span v-else class="jr-product-cell__name">{{ item.name }}</span>
              </span>
            </div>
            <p class="jr-stock-urgency__meta">
              <span v-if="item.sku">{{ item.sku }}</span>
              <span v-if="item.category_name"> · {{ item.category_name }}</span>
              <span v-if="item.brand_name"> · {{ item.brand_name }}</span>
            </p>
          </div>
          <div class="jr-stock-urgency__row-aside">
            <JRBadge
              :value="statusLabel(item.status)"
              :severity="statusSeverity(item.status)" />
            <span
              class="jr-stock-urgency__qty"
              :class="{
                'jr-stock-urgency__qty--alert':
                  item.status === 'critical' ||
                  item.status === 'out' ||
                  item.status === 'low',
              }">
              {{ formatQty(item.total_stock) }}
            </span>
          </div>
        </li>
      </ul>
      <Paginator
        v-if="totalRows > 0"
        class="jr-stock-urgency__pager"
        :rows="perPage"
        :totalRecords="totalRows"
        :first="tableFirst"
        template="PrevPageLink CurrentPageReport NextPageLink"
        currentPageReportTemplate="{first}–{last} of {totalRecords}"
        @page="onPage" />
    </div>

    <!-- Desktop / tablet table (lazy server pages) -->
    <div
      v-else
      class="jr-stock-urgency__table"
      :aria-busy="loading ? 'true' : 'false'">
      <JRDataTable
        :value="items"
        :loading="loading"
        dataKey="id"
        lazy
        :paginator="totalRows > 0"
        :rows="perPage"
        :totalRecords="totalRows"
        :first="tableFirst"
        paginatorTemplate="FirstPageLink PrevPageLink PageLinks NextPageLink LastPageLink CurrentPageReport"
        currentPageReportTemplate="{first}–{last} of {totalRecords}"
        scrollable
        stripedRows
        @page="onPage">
        <template #empty>
          <JREmptyState
            v-if="!loading"
            :title="emptyTitle"
            :description="emptyDescription">
            <JRButton
              v-if="loadError"
              type="button"
              variant="ghost"
              size="sm"
              @click="refresh">
              {{ $t("common.refresh") }}
            </JRButton>
            <JRButton
              v-else-if="hasFilters"
              type="button"
              variant="ghost"
              size="sm"
              @click="clearFilters">
              {{ $t("stockUrgency.clearFilters") }}
            </JRButton>
          </JREmptyState>
        </template>

        <Column :header="$t('stockUrgency.colStatus')" style="width: 8rem">
          <template #body="{ data }">
            <JRBadge
              :value="statusLabel(data.status)"
              :severity="statusSeverity(data.status)" />
          </template>
        </Column>
        <Column field="name" :header="$t('products.colName')">
          <template #body="{ data }">
            <div class="jr-product-cell">
              <button
                type="button"
                class="jr-product-cell__thumb"
                :aria-label="$t('products.viewImages')"
                @click="openImageGallery(data.id)">
                <img
                  v-if="productImageSrc(data)"
                  :key="productImageKey(data)"
                  :src="productImageSrc(data)"
                  alt=""
                  class="jr-product-cell__img"
                  width="44"
                  height="44"
                  loading="lazy"
                  decoding="async"
                  @error="onProductImageError(data)" />
                <span v-else class="jr-product-cell__ph" aria-hidden="true" />
              </button>
              <span class="jr-product-cell__text">
                <router-link
                  v-if="canViewProduct"
                  class="jr-product-cell__name jr-product-cell__name--link"
                  :to="productViewTo(data.id)">
                  {{ data.name }}
                </router-link>
                <span v-else class="jr-product-cell__name">{{ data.name }}</span>
                <span v-if="data.sku" class="jr-product-cell__meta">{{ data.sku }}</span>
              </span>
            </div>
          </template>
        </Column>
        <Column field="category_name" :header="$t('products.colCategory')">
          <template #body="{ data }">
            {{ data.category_name || "—" }}
          </template>
        </Column>
        <Column field="brand_name" :header="$t('products.colBrand')">
          <template #body="{ data }">
            {{ data.brand_name || data.default_brand?.name || "—" }}
          </template>
        </Column>
        <Column
          field="total_stock"
          :header="$t('products.colOnHand')"
          headerClass="jr-col-qty"
          bodyClass="jr-col-qty">
          <template #body="{ data }">
            <span
              :class="{
                'jr-stock-urgency__qty--alert':
                  data.status === 'critical' ||
                  data.status === 'out' ||
                  data.status === 'low',
              }">
              {{ formatQty(data.total_stock) }}
            </span>
          </template>
        </Column>
        <Column
          field="reorder_level"
          :header="$t('products.colReorder')"
          headerClass="jr-col-qty"
          bodyClass="jr-col-qty">
          <template #body="{ data }">
            {{ formatQty(data.reorder_level) }}
          </template>
        </Column>
        <Column
          field="stock_difference"
          :header="$t('stockUrgency.colGap')"
          headerClass="jr-col-qty"
          bodyClass="jr-col-qty">
          <template #body="{ data }">
            {{ formatGap(data.stock_difference) }}
          </template>
        </Column>
      </JRDataTable>
    </div>
  </JRPage>
</template>

<script>
import { computed, getCurrentInstance, onMounted, onUnmounted, ref, watch } from "vue";
import axios from "axios";
import Column from "primevue/column";
import Message from "primevue/message";
import Paginator from "primevue/paginator";
import ProductImagesDrawer from "@components/inventory/ProductImagesDrawer.vue";
import {
  JRPage,
  JRPageHeader,
  JRToolbar,
  JRButton,
  JRSelect,
  JRInput,
  JRField,
  JRCheckbox,
  JRBadge,
  JRDataTable,
  JREmptyState,
} from "@ui";
import {
  getStockStatus,
  stockStatusSeverity,
} from "@/components/inventory/dashboard/components/stockStatus.js";

const ENDPOINT = "/api/reports/stock-urgency/";
const EXPORT_ENDPOINT = "/api/export/stock-urgency/";
const PHONE_MQ = "(max-width: 767.98px)";

function formatQty(value) {
  if (value === null || value === undefined || value === "") return "—";
  const n = Number(value);
  if (!Number.isFinite(n)) return "—";
  if (Math.abs(n - Math.round(n)) < 1e-9) return String(Math.round(n));
  return n.toLocaleString("en-US", {
    maximumFractionDigits: 2,
    minimumFractionDigits: 0,
  });
}

function formatGap(value) {
  const n = Number(value);
  if (!Number.isFinite(n)) return "—";
  const abs = Math.abs(n);
  const body =
    Math.abs(abs - Math.round(abs)) < 1e-9
      ? String(Math.round(abs))
      : abs.toLocaleString("en-US", {
          maximumFractionDigits: 2,
          minimumFractionDigits: 0,
        });
  if (n > 0) return `+${body}`;
  if (n < 0) return `−${body}`;
  return body;
}

export default {
  name: "StockUrgencyReportView",
  components: {
    Column,
    Message,
    Paginator,
    ProductImagesDrawer,
    JRPage,
    JRPageHeader,
    JRToolbar,
    JRButton,
    JRSelect,
    JRInput,
    JRField,
    JRCheckbox,
    JRBadge,
    JRDataTable,
    JREmptyState,
  },
  setup() {
    const { proxy } = getCurrentInstance();
    const items = ref([]);
    const stats = ref({
      total: 0,
      critical: 0,
      out: 0,
      low: 0,
      healthy: 0,
    });
    const loading = ref(true);
    const exporting = ref(false);
    const loadError = ref(false);
    const currentPage = ref(1);
    const perPage = ref(50);
    const totalRows = ref(0);
    const warehouseId = ref(null);
    const categoryId = ref(null);
    const brandId = ref(null);
    const statusFilter = ref(null);
    const search = ref("");
    const attentionOnly = ref(false);
    const warehouses = ref([]);
    const categories = ref([]);
    const brands = ref([]);
    const isMobile = ref(false);
    const selectedProductId = ref(null);
    const galleryVisible = ref(false);
    const imageEpoch = ref(0);
    const brokenImages = ref({});
    let searchTimer = null;
    let mq = null;

    const pageOptions = [
      { label: "25", value: 25 },
      { label: "50", value: 50 },
      { label: "100", value: 100 },
    ];

    const canViewProduct = computed(
      () => !!proxy?.hasPermission?.("appinventory.view_product")
    );

    const warehouseOptions = computed(() => warehouses.value);
    const categoryOptions = computed(() => categories.value);
    const brandOptions = computed(() => brands.value);
    const statusOptions = computed(() =>
      ["critical", "out", "low", "healthy"].map((value) => ({
        value,
        label: proxy?.$t?.(`stockUrgency.status.${value}`) || value,
      }))
    );

    const tableFirst = computed(() => (currentPage.value - 1) * perPage.value);

    const hasFilters = computed(
      () =>
        !!warehouseId.value ||
        !!categoryId.value ||
        !!brandId.value ||
        !!statusFilter.value ||
        !!search.value.trim() ||
        attentionOnly.value
    );

    const emptyTitle = computed(() => {
      if (loadError.value) return proxy?.$t?.("stockUrgency.emptyLoadError");
      if (hasFilters.value) return proxy?.$t?.("stockUrgency.emptyFiltered");
      return proxy?.$t?.("stockUrgency.emptyNone");
    });

    const emptyDescription = computed(() => {
      if (loadError.value) return proxy?.$t?.("stockUrgency.emptyLoadErrorDesc");
      if (hasFilters.value) return proxy?.$t?.("stockUrgency.emptyFilteredDesc");
      return proxy?.$t?.("stockUrgency.emptyNoneDesc");
    });

    const galleryHeader = computed(() => {
      const hit = items.value.find((p) => p.id === selectedProductId.value);
      return hit?.name
        ? proxy?.$t?.("products.viewImages") + ` — ${hit.name}`
        : proxy?.$t?.("products.viewImages");
    });

    function productViewTo(id) {
      return {
        name: "product-form",
        query: { mode: "view", id },
      };
    }

    function statusLabel(status) {
      const key = `stockUrgency.status.${status || "healthy"}`;
      return proxy?.$t?.(key) || status;
    }

    function statusSeverity(status) {
      return stockStatusSeverity(status || getStockStatus({ total_stock: 0 }));
    }

    function productImageSrc(product) {
      if (!product?.id || brokenImages.value[product.id]) return "";
      return product.image || "";
    }

    function productImageKey(product) {
      return `img-${product.id}-${imageEpoch.value}-${product.image || "none"}`;
    }

    function onProductImageError(product) {
      if (!product?.id) return;
      brokenImages.value = { ...brokenImages.value, [product.id]: true };
    }

    function openImageGallery(id) {
      selectedProductId.value = id;
      galleryVisible.value = true;
    }

    function onGalleryVisible(visible) {
      galleryVisible.value = visible;
      if (!visible) selectedProductId.value = null;
    }

    function onGalleryImagesChanged() {
      imageEpoch.value += 1;
      loadReport();
    }

    function unwrapList(data) {
      if (Array.isArray(data)) return data;
      if (Array.isArray(data?.items)) return data.items;
      if (Array.isArray(data?.results)) return data.results;
      return [];
    }

    async function loadFilterOptions() {
      try {
        const [whRes, catRes, brandRes] = await Promise.all([
          axios.get("/api/warehouses-provider/", {
            params: { page: 1, per_page: 200, ordering: "name" },
          }).catch(() =>
            axios.get("/api/warehouses/", { params: { page_size: 200 } })
          ),
          axios.get("/api/productcategory-provider/", {
            params: { page: 1, per_page: 300, ordering: "name" },
          }),
          axios.get("/api/productbrand/", { params: { page_size: 300 } }),
        ]);
        warehouses.value = unwrapList(whRes.data)
          .filter((row) => row.is_active !== false)
          .map((row) => ({
            label: row.is_default
              ? proxy?.$t?.("stockUrgency.warehouseDefault", {
                  name: row.name,
                }) || `${row.name} (Default)`
              : row.name,
            value: row.id,
          }));
        categories.value = unwrapList(catRes.data).map((row) => ({
          label: row.name,
          value: row.id,
        }));
        brands.value = unwrapList(brandRes.data).map((row) => ({
          label: row.name,
          value: row.id,
        }));
      } catch (err) {
        console.error("Stock urgency filters failed", err);
        warehouses.value = [];
        categories.value = [];
        brands.value = [];
      }
    }

    function buildFilterParams() {
      const params = {};
      if (warehouseId.value) params.warehouse = warehouseId.value;
      if (categoryId.value) params.category = categoryId.value;
      if (brandId.value) params.brand = brandId.value;
      if (statusFilter.value) params.status = statusFilter.value;
      if (search.value.trim()) params.search = search.value.trim();
      if (attentionOnly.value) params.attention_only = "true";
      return params;
    }

    async function loadReport() {
      loading.value = true;
      loadError.value = false;
      brokenImages.value = {};
      try {
        const params = {
          page: currentPage.value,
          per_page: perPage.value,
          ...buildFilterParams(),
        };

        const { data } = await axios.get(ENDPOINT, { params });
        items.value = Array.isArray(data?.items) ? data.items : [];
        totalRows.value = Number(data?.totalRows) || 0;
        stats.value = {
          total: Number(data?.stats?.total) || 0,
          critical: Number(data?.stats?.critical) || 0,
          out: Number(data?.stats?.out) || 0,
          low: Number(data?.stats?.low) || 0,
          healthy: Number(data?.stats?.healthy) || 0,
        };
      } catch (err) {
        console.error("Stock urgency report failed", err);
        items.value = [];
        totalRows.value = 0;
        loadError.value = true;
        proxy?.notifyToastError?.(proxy?.$t?.("stockUrgency.loadError"));
      } finally {
        loading.value = false;
      }
    }

    async function downloadExcel() {
      if (exporting.value) return;
      exporting.value = true;
      try {
        const response = await axios.get(EXPORT_ENDPOINT, {
          params: buildFilterParams(),
          responseType: "blob",
        });
        const blob = new Blob([response.data], {
          type:
            response.headers["content-type"] ||
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        });
        const stamp = new Date().toISOString().slice(0, 10);
        const link = document.createElement("a");
        link.href = window.URL.createObjectURL(blob);
        link.download = `stock_urgency_${stamp}.xlsx`;
        link.click();
        window.URL.revokeObjectURL(link.href);
        proxy?.notifyToastSuccess?.(proxy?.$t?.("stockUrgency.exportSuccess"));
      } catch (err) {
        console.error("Stock urgency Excel export failed", err);
        proxy?.notifyToastError?.(proxy?.$t?.("stockUrgency.exportError"));
      } finally {
        exporting.value = false;
      }
    }

    function refresh() {
      loadReport();
    }

    function clearFilters() {
      warehouseId.value = null;
      categoryId.value = null;
      brandId.value = null;
      statusFilter.value = null;
      search.value = "";
      attentionOnly.value = false;
      currentPage.value = 1;
      loadReport();
    }

    function onPage(event) {
      const nextPage = Math.floor(event.first / event.rows) + 1;
      const nextPerPage = event.rows;
      const pageChanged = nextPage !== currentPage.value;
      const sizeChanged = nextPerPage !== perPage.value;
      currentPage.value = nextPage;
      perPage.value = nextPerPage;
      if (pageChanged && !sizeChanged) {
        loadReport();
      }
    }

    function syncViewport() {
      isMobile.value =
        typeof window !== "undefined" &&
        window.matchMedia &&
        window.matchMedia(PHONE_MQ).matches;
    }

    watch(
      [warehouseId, categoryId, brandId, statusFilter, attentionOnly, perPage],
      () => {
        currentPage.value = 1;
        loadReport();
      }
    );

    watch(search, () => {
      if (searchTimer) clearTimeout(searchTimer);
      searchTimer = setTimeout(() => {
        currentPage.value = 1;
        loadReport();
      }, 300);
    });

    onMounted(async () => {
      syncViewport();
      mq = window.matchMedia?.(PHONE_MQ);
      mq?.addEventListener?.("change", syncViewport);
      await loadFilterOptions();
      await loadReport();
    });

    onUnmounted(() => {
      if (searchTimer) clearTimeout(searchTimer);
      mq?.removeEventListener?.("change", syncViewport);
    });

    return {
      items,
      stats,
      loading,
      exporting,
      loadError,
      currentPage,
      perPage,
      totalRows,
      warehouseId,
      categoryId,
      brandId,
      statusFilter,
      search,
      attentionOnly,
      warehouseOptions,
      categoryOptions,
      brandOptions,
      statusOptions,
      pageOptions,
      isMobile,
      tableFirst,
      hasFilters,
      emptyTitle,
      emptyDescription,
      canViewProduct,
      productViewTo,
      selectedProductId,
      galleryVisible,
      galleryHeader,
      formatQty,
      formatGap,
      statusLabel,
      statusSeverity,
      productImageSrc,
      productImageKey,
      onProductImageError,
      openImageGallery,
      onGalleryVisible,
      onGalleryImagesChanged,
      refresh,
      downloadExcel,
      clearFilters,
      onPage,
    };
  },
};
</script>

<style scoped>
.jr-stock-urgency__info {
  margin: 0 0 0.75rem;
}

/* Keep toolbar + filter strip inside the page width (JR actions use nowrap). */
:deep(.jr-toolbar) {
  min-width: 0;
  max-width: 100%;
}

:deep(.jr-toolbar__start),
:deep(.jr-toolbar__stats),
:deep(.jr-toolbar__actions) {
  min-width: 0;
}

:deep(.jr-toolbar__actions) {
  flex-wrap: wrap;
  justify-content: flex-end;
}

.jr-stock-urgency__search {
  width: 100%;
  min-width: 0;
  max-width: 22rem;
}

.jr-stock-urgency__filters {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(11rem, 1fr));
  gap: 0.75rem 1rem;
  margin: 0.75rem 0 1rem;
  align-items: end;
  padding: 0.75rem;
  background: var(--color-jr-surface);
  border: 1px solid var(--color-jr-border);
  border-radius: 0;
  box-sizing: border-box;
  max-width: 100%;
  min-width: 0;
}

.jr-stock-urgency__attention {
  align-self: end;
}

.jr-stock-urgency__filter-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: end;
  justify-content: flex-start;
  gap: 0.5rem;
  min-width: 0;
}

.jr-stock-urgency__excel-icon {
  display: inline-block;
  vertical-align: -0.15em;
  margin-right: 0.35rem;
}

.jr-stock-urgency__stats {
  display: flex;
  flex-wrap: wrap;
  gap: 0.35rem;
  max-width: 100%;
}

.jr-stock-urgency__entries {
  width: 5.5rem;
  min-width: 5.5rem;
  max-width: 5.5rem;
  flex: 0 0 auto;
}

.jr-stock-urgency__table {
  margin-top: 0.25rem;
}

.jr-product-cell {
  display: flex;
  align-items: center;
  gap: 0.65rem;
  min-width: 0;
}

.jr-product-cell__text {
  display: flex;
  flex-direction: column;
  gap: 0.15rem;
  min-width: 0;
  flex: 1;
}

.jr-product-cell__name {
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--color-jr-text);
}

.jr-product-cell__name--link {
  color: var(--color-jr-primary);
  text-decoration: none;
}

.jr-product-cell__name--link:hover {
  text-decoration: underline;
}

.jr-product-cell__meta {
  font-size: 0.75rem;
  color: var(--color-jr-muted);
}

.jr-product-cell__thumb {
  flex-shrink: 0;
  width: 2.75rem;
  height: 2.75rem;
  padding: 0;
  border: 1px solid var(--color-jr-border);
  border-radius: 0;
  background: var(--color-jr-surface-muted);
  cursor: pointer;
  overflow: hidden;
}

.jr-product-cell__thumb:focus-visible {
  outline: 2px solid var(--color-jr-primary);
  outline-offset: 2px;
}

.jr-product-cell__img,
.jr-product-cell__ph {
  display: block;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.jr-product-cell__ph {
  background: var(--color-jr-border);
}

.jr-stock-urgency__qty--alert {
  color: var(--color-jr-danger-text);
  font-weight: 600;
}

.jr-stock-urgency__mobile {
  margin-top: 0.5rem;
}

.jr-stock-urgency__rows {
  list-style: none;
  margin: 0;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.jr-stock-urgency__row {
  display: flex;
  justify-content: space-between;
  gap: 0.75rem;
  padding: 0.75rem;
  background: var(--color-jr-surface);
  border: 1px solid var(--color-jr-border);
  border-radius: var(--radius-jr-panel);
}

.jr-stock-urgency__row-main {
  min-width: 0;
  flex: 1;
}

.jr-stock-urgency__meta {
  margin: 0.25rem 0 0;
  font-size: 0.75rem;
  color: var(--color-jr-muted);
}

.jr-stock-urgency__row-aside {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 0.35rem;
  flex-shrink: 0;
}

.jr-stock-urgency__qty {
  font-size: 0.875rem;
  font-weight: 600;
  color: var(--color-jr-text);
  font-variant-numeric: tabular-nums;
}

.jr-stock-urgency__table :deep(th.jr-col-qty),
.jr-stock-urgency__table :deep(td.jr-col-qty) {
  font-variant-numeric: tabular-nums;
  text-align: right;
}

.jr-stock-urgency__table :deep(th.jr-col-qty .p-datatable-column-header-content) {
  justify-content: flex-end;
}

.jr-stock-urgency__pager {
  margin-top: 0.75rem;
}

@media (max-width: 767.98px) {
  .jr-stock-urgency__filters {
    grid-template-columns: 1fr;
    padding: 0.65rem;
  }

  .jr-stock-urgency__search {
    max-width: none;
  }
}
</style>
