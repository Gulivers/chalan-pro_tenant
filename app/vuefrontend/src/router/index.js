import { createRouter, createWebHistory } from "vue-router";
import axios from "axios";
import { fetchBillingStatus } from "@/api/billing";
import authService from "@/auth/authService";
import { useAuthStore } from "@/stores/auth";

// ───────────────────────────────────────────────────────────
// LAZY IMPORTS (ordenado por módulos)
// ───────────────────────────────────────────────────────────

const LoginView = () => import("@/components/auth/LoginView.vue");
const HomeView = () => import("@views/HomeView.vue");
const AboutView = () => import("@/views/AboutView.vue");
const OnboardingView = () => import("@views/OnboardingView.vue");
const BillingPage = () => import("@views/BillingPage.vue");
const BillingSuccessView = () => import("@views/BillingSuccessView.vue");
const JobMap = () => import("@components/houses/JobMap.vue");
const SupervisorCommunitiesList = () =>
  import("@components/houses/SupervisorCommunitiesList.vue");
const PasswordReset = () => import("@/components/auth/PasswordReset.vue");
const PasswordResetConfirm = () =>
  import("@/components/auth/PasswordResetConfirm.vue");

// Contracts
const ContractListView = () => import("@views/contract/ContractListView.vue");
const ContractFormComponent = () =>
  import("@components/contracts/ContractFormComponent.vue");
const WorkPricesView = () => import("@views/contract/WorkPricesView.vue");
const WorkPriceFormComponent = () =>
  import("@components/contracts/WorkPriceFormComponent.vue");
const WorkPricesBuilderComponent = () =>
  import("@components/contracts/WorkPricesBuilderComponent.vue");
const WeeklySummaryListComponent = () =>
  import("@components/contracts/WeeklySummaryListComponent.vue");

// Schedule & Chat
const ScheduleComponent = () =>
  import("@components/schedule/ScheduleComponent.vue");
const WorkOrderViewerView = () =>
  import("@views/transactions/WorkOrderViewerView.vue");

// Inventory
const ProductForm = () => import("@components/inventory/ProductForm.vue");
const WarehouseListView = () =>
  import("@views/inventory/WarehouseListView.vue");
const WareHouseFormComponent = () =>
  import("@components/inventory/WarehouseFormComponent.vue");
const DynamicForm = () => import("@components/inventory/DynamicForm.vue");
const ProductCategoryView = () =>
  import("@views/inventory/ProductCategoryView.vue");
const ProductBrandView = () => import("@views/inventory/ProductBrandView.vue");
const ReportsExportsView = () =>
  import("@views/reports/ReportsExportsView.vue");
const UnitOfMeasureView = () =>
  import("@views/inventory/UnitOfMeasureView.vue");
const UnitCategoryView = () => import("@views/inventory/UnitCategoryView.vue");
const PriceTypeView = () => import("@views/inventory/PriceTypeView.vue");
const ProductListView = () => import("@views/inventory/ProductListView.vue");
const SerializedItemListView = () =>
  import("@views/inventory/SerializedItemListView.vue");
const SerializedItemForm = () =>
  import("@components/inventory/SerializedItemForm.vue");
const InventoryDashboardView = () =>
  import("@views/inventory/InventoryDashboardView.vue");
const StockUrgencyReportView = () =>
  import("@views/inventory/StockUrgencyReportView.vue");
const InventoryTransferListView = () =>
  import("@views/inventory/InventoryTransferListView.vue");
const InventoryTransferForm = () =>
  import("@components/inventory/InventoryTransferForm.vue");
const InventoryMasterDataSetupView = () =>
  import("@views/InventoryMasterDataSetupView.vue");

// Parties (Builder, Job, House Model)
const BuilderView = () => import("@views/parties/BuilderView.vue");
const BuilderFormView = () => import("@views/parties/BuilderFormView.vue");
const JobView = () => import("@views/parties/JobView.vue");
const JobFormView = () => import("@views/parties/JobFormView.vue");
const HouseModelView = () => import("@views/parties/HouseModelView.vue");
const HouseModelFormView = () =>
  import("@views/parties/HouseModelFormView.vue");

// Transactions
const DocTypeListView = () => import("@views/transactions/DocTypeListView.vue");
const DocTypeForm = () => import("@components/transactions/DocTypeForm.vue");
const UserPermissionsHub = () =>
  import("@views/auth/UserPermissionsHub.vue");
const UserAdminForm = () => import("@components/auth/UserForm.vue");
const GroupAdminForm = () => import("@components/auth/GroupForm.vue");
const PartyTypeListView = () =>
  import("@views/transactions/PartyTypeListView.vue");
const PartyTypeForm = () =>
  import("@components/transactions/PartyTypeForm.vue");
const PartyCategoryListView = () =>
  import("@views/transactions/PartyCategoryListView.vue");
const PartyCategoryForm = () =>
  import("@components/transactions/PartyCategoryForm.vue");
const TransactionForm = () =>
  import("@components/transactions/TransactionForm.vue");
const TransactionListView = () =>
  import("@views/transactions/TransactionListView.vue");
const WorkAccountSelect = () =>
  import("@components/transactions/WorkAccountSelect.vue");
const WorkAccountListView = () =>
  import("@views/transactions/WorkAccountListView.vue");
const MissingMaterialView = () =>
  import("@views/material/MissingMaterialView.vue");
const MaterialRequestListView = () =>
  import("@views/material/MaterialRequestListView.vue");
const MaterialRequestDetailView = () =>
  import("@views/material/MaterialRequestDetailView.vue");

// Crews and Fleet
const CategoryListView = () => import("@views/crews/CategoryListView.vue");
const CrewListView = () => import("@views/crews/CrewListView.vue");
const AbsenceReasonListView = () =>
  import("@views/crews/AbsenceReasonListView.vue");
const TruckListView = () => import("@views/crews/TruckListView.vue");
const TruckAssignmentListView = () =>
  import("@views/crews/TruckAssignmentListView.vue");
const CategoryForm = () => import("@components/crews/CategoryForm.vue");
const CrewForm = () => import("@components/crews/CrewForm.vue");
const AbsenceReasonForm = () =>
  import("@components/crews/AbsenceReasonForm.vue");
const TruckForm = () => import("@components/crews/TruckForm.vue");
const TruckAssignmentForm = () =>
  import("@components/crews/TruckAssignmentForm.vue");
const WorkOrderWorkflowView = () =>
  import("@views/schedule/WorkOrderWorkflowView.vue");
const WorkOrderStatusMonitorView = () =>
  import("@views/schedule/WorkOrderStatusMonitorView.vue");

// ───────────────────────────────────────────────────────────
// EXPORT ROUTER
// ───────────────────────────────────────────────────────────

const routes = [
  {
    path: "/login",
    name: "login",
    component: LoginView,
    meta: { hideNavbar: true, hideFooter: true, requiresAuth: false },
  },
  {
    path: "/onboarding",
    name: "onboarding",
    component: OnboardingView,
    meta: { hideNavbar: true, hideFooter: true, requiresAuth: false },
  },
  {
    path: "/onboarding/verify",
    name: "onboarding-verify",
    component: () => import("@/views/OnboardingVerifyView.vue"),
    meta: { hideNavbar: true, hideFooter: true, requiresAuth: false },
  },
  {
    path: "/logout",
    name: "logout",
    beforeEnter: (to, from, next) => {
      authService.handleLogout().finally(() => next({ name: "login" }));
    },
  },
  {
    path: "/map",
    name: "JobMap",
    component: JobMap,
    meta: { requiresAuth: true, requiredPermissions: [] },
  },
  {
    path: "/supervisor-communities",
    name: "SupervisorCommunitiesList",
    component: SupervisorCommunitiesList,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["ctrctsapp.add_contract"],
    },
  },
  {
    path: "/reset_password",
    name: "reset_password",
    component: PasswordReset,
    meta: { hideNavbar: true, hideFooter: true, requiresAuth: false },
  },
  {
    path: "/reset-password-confirm",
    name: "reset_password_confirm",
    component: PasswordResetConfirm,
    meta: { hideNavbar: true, hideFooter: true, requiresAuth: false },
  },
  {
    path: "/home",
    redirect: { name: "home" },
  },
  {
    path: "/",
    name: "home",
    component: HomeView,
    meta: { requiresAuth: true, requiredPermissions: [] },
  },
  {
    path: "/about",
    name: "about",
    component: AboutView,
    meta: { requiresAuth: false, requiredPermissions: [] },
  },
  {
    path: "/billing",
    name: "billing",
    component: BillingPage,
    meta: {
      requiresAuth: true,
      requiredPermissions: [],
      billingExempt: true,
      tenantAccessExempt: true,
    },
  },
  {
    path: "/billing/success",
    name: "billing-success",
    component: BillingSuccessView,
    meta: {
      requiresAuth: true,
      requiredPermissions: [],
      billingExempt: true,
      tenantAccessExempt: true,
    },
  },
  {
    path: "/account-suspended",
    name: "account-suspended",
    component: () => import("@/components/auth/AccountSuspendedView.vue"),
    meta: {
      requiresAuth: true,
      requiredPermissions: [],
      billingExempt: true,
      tenantAccessExempt: true,
      hideNavbar: true,
      hideFooter: true,
    },
  },
  {
    path: "/contracts",
    name: "contracts",
    component: ContractListView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["ctrctsapp.view_contract"],
    },
  },
  {
    path: "/contract-form",
    name: "contract-form",
    component: ContractFormComponent,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["ctrctsapp.add_contract"],
    },
  },
  {
    path: "/contract-edit/edit/:id",
    name: "contract-edit",
    component: ContractFormComponent,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["ctrctsapp.change_contract"],
    },
  },
  {
    path: "/contract-view/view/:id",
    name: "contract-view",
    component: ContractFormComponent,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["ctrctsapp.view_contract"],
    },
  },
  {
    path: "/work-prices",
    name: "work-prices",
    component: WorkPricesView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["ctrctsapp.view_workprice"],
    },
  },
  {
    path: "/work-prices-form",
    name: "work-prices-form",
    component: WorkPriceFormComponent,
    // props: true,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["ctrctsapp.add_workprice"],
    },
  },
  {
    path: "/work-prices/form",
    redirect: { name: "work-prices-form" },
  },
  {
    path: "/work-prices/edit/:id",
    name: "work-prices-edit",
    component: WorkPriceFormComponent,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["ctrctsapp.change_workprice"],
    },
  },
  {
    path: "/work-prices/view/:id",
    name: "work-prices-view",
    component: WorkPriceFormComponent,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["ctrctsapp.view_workprice"],
    },
  },
  {
    path: "/work-prices-builders",
    name: "work-prices-builders",
    component: WorkPricesBuilderComponent,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["ctrctsapp.change_workprice"],
    },
  },
  {
    path: "/weekly-summary-list/",
    name: "weekly-summary-list",
    component: WeeklySummaryListComponent,
    // props: true,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["ctrctsapp.view_contract"],
    },
  },
  {
    path: "/schedule",
    name: "schedule",
    component: ScheduleComponent,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appschedule.view_event"],
    },
  },
  {
    path: "/chat-general",
    redirect: { name: "work-order-viewer-general" },
  },

  // ───────────────────────────────────────────────────────────
  // INVENTORY MODULE
  // ───────────────────────────────────────────────────────────
  {
    path: "/inventory-dashboard",
    name: "inventory-dashboard",
    component: InventoryDashboardView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.view_product"],
    },
  },
  {
    path: "/stock-urgency",
    name: "stock-urgency-report",
    component: StockUrgencyReportView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.view_product"],
    },
  },
  {
    path: "/reports-exports",
    name: "reports-exports",
    component: ReportsExportsView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["apptransactions.change_workaccount"],
    },
  },
  {
    path: "/inventory-transfers",
    name: "inventory-transfer-list",
    component: InventoryTransferListView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.view_inventorytransfer"],
    },
  },
  {
    path: "/inventory-transfers/form",
    name: "inventory-transfer-form",
    component: InventoryTransferForm,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.add_inventorytransfer"],
    },
  },
  {
    path: "/inventory-transfers/view/:id",
    name: "inventory-transfer-view",
    component: InventoryTransferForm,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.view_inventorytransfer"],
    },
  },
  {
    path: "/inventory-transfers/edit/:id",
    name: "inventory-transfer-edit",
    component: InventoryTransferForm,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.change_inventorytransfer"],
    },
  },
  {
    path: "/warehouses",
    name: "warehouses",
    component: WarehouseListView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.view_warehouse"],
    },
  },
  {
    path: "/warehouse-form",
    name: "warehouse-form",
    component: WareHouseFormComponent,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.add_warehouse"],
    },
  },
  {
    path: "/warehouse/view/:id",
    name: "warehouse-view",
    component: WareHouseFormComponent,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.view_warehouse"],
    },
  },
  {
    path: "/warehouse/edit/:id",
    name: "warehouse-edit",
    component: WareHouseFormComponent,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.change_warehouse"],
    },
  },
  {
    path: "/product-categories",
    name: "product-categories",
    component: ProductCategoryView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.view_productcategory"],
    },
  },
  {
    path: "/product-category/form",
    name: "product-category-form",
    component: DynamicForm,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.add_productcategory"],
    },
    props: () => ({
      schemaEndpoint: "/api/schema/product-category/",
      apiEndpoint: "/api/productcategory/",
      formTitle: "Create Product Category",
      redirectAfterSave: "/product-categories",
      readOnly: false,
      objectId: null,
    }),
  },
  {
    path: "/product-category/view/:id",
    name: "product-category-view",
    component: DynamicForm,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.view_productcategory"],
    },
    props: (route) => ({
      schemaEndpoint: "/api/schema/productcategory/",
      apiEndpoint: "/api/productcategory/",
      objectId: route.params.id,
      formTitle: "View Product Category",
      readOnly: true,
    }),
  },
  {
    path: "/product-category/edit/:id",
    name: "product-category-edit",
    component: DynamicForm,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.change_productcategory"],
    },
    props: (route) => ({
      schemaEndpoint: "/api/schema/productcategory/",
      apiEndpoint: "/api/productcategory/",
      objectId: route.params.id,
      formTitle: "Edit Product Category",
      redirectAfterSave: "/product-categories",
      readOnly: false,
    }),
  },
  {
    path: "/product-brands",
    name: "product-brands",
    component: ProductBrandView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.view_productbrand"],
    },
  },
  {
    path: "/product-brand/form",
    name: "product-brand-form",
    component: DynamicForm,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.add_productbrand"],
    },
    props: {
      schemaEndpoint: "/api/schema/productbrand/",
      apiEndpoint: "/api/productbrand/",
      formTitle: "Create Product Brand",
      readOnly: false,
      objectId: null,
      redirectAfterSave: "/product-brands",
    },
  },
  {
    path: "/product-brand/edit/:id",
    name: "product-brand-edit",
    component: DynamicForm,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.change_productbrand"],
    },
    props: (route) => ({
      schemaEndpoint: "/api/schema/productbrand/",
      apiEndpoint: "/api/productbrand/",
      objectId: route.params.id,
      formTitle: "Edit Product Brand",
      readOnly: false,
      redirectAfterSave: "/product-brands",
    }),
  },
  {
    path: "/product-brand/view/:id",
    name: "product-brand-view",
    component: DynamicForm,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.view_productbrand"],
    },
    props: (route) => ({
      schemaEndpoint: "/api/schema/productbrand/",
      apiEndpoint: "/api/productbrand/",
      objectId: route.params.id,
      formTitle: "View Product Brand",
      readOnly: true,
      redirectAfterSave: "/product-brands",
    }),
  },
  {
    path: "/unit-measures",
    name: "unit-measures",
    component: UnitOfMeasureView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.view_unitofmeasure"],
    },
  },
  {
    path: "/unit-measure/form",
    name: "unit-measure-form",
    component: DynamicForm,
    props: {
      schemaEndpoint: "/api/schema/unitofmeasure/",
      apiEndpoint: "/api/unitsofmeasure/",
      formTitle: "Create Unit of Measure",
      redirectAfterSave: "/unit-measures",
      readOnly: false,
    },
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.add_unitofmeasure"],
    },
  },
  {
    path: "/unit-measure/view/:id",
    name: "unit-measure-view",
    component: DynamicForm,
    props: (route) => ({
      schemaEndpoint: "/api/schema/unitofmeasure/",
      apiEndpoint: "/api/unitsofmeasure/",
      objectId: route.params.id,
      formTitle: "View Unit of Measure",
      redirectAfterSave: "/unit-measures",
      readOnly: true,
    }),
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.view_unitofmeasure"],
    },
  },
  {
    path: "/unit-measure/edit/:id",
    name: "unit-measure-edit",
    component: DynamicForm,
    props: (route) => ({
      schemaEndpoint: "/api/schema/unitofmeasure/",
      apiEndpoint: "/api/unitsofmeasure/",
      objectId: route.params.id,
      formTitle: "Edit Unit of Measure",
      redirectAfterSave: "/unit-measures",
      readOnly: false,
    }),
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.change_unitofmeasure"],
    },
  },
  {
    path: "/unit-categories",
    name: "unit-categories",
    component: UnitCategoryView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.view_unitcategory"],
    },
  },
  {
    path: "/unit-category/form",
    name: "unit-category-form",
    component: DynamicForm,
    props: {
      schemaEndpoint: "/api/schema/unitcategory/",
      apiEndpoint: "/api/unitcategory/",
      formTitle: "Create Unit Category",
      redirectAfterSave: "/unit-categories",
      readOnly: false,
    },
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.add_unitcategory"],
    },
  },
  {
    path: "/unit-category/view/:id",
    name: "unit-category-view",
    component: DynamicForm,
    props: (route) => ({
      schemaEndpoint: "/api/schema/unitcategory/",
      apiEndpoint: "/api/unitcategory/",
      objectId: route.params.id,
      formTitle: "View Unit Category",
      redirectAfterSave: "/unit-categories",
      readOnly: true,
    }),
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.view_unitcategory"],
    },
  },
  {
    path: "/unit-category/edit/:id",
    name: "unit-category-edit",
    component: DynamicForm,
    props: (route) => ({
      schemaEndpoint: "/api/schema/unitcategory/",
      apiEndpoint: "/api/unitcategory/",
      objectId: route.params.id,
      formTitle: "Edit Unit Category",
      redirectAfterSave: "/unit-categories",
      readOnly: false,
    }),
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.change_unitcategory"],
    },
  },
  {
    path: "/price-types",
    name: "price-types",
    component: PriceTypeView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.view_pricetype"],
    },
  },
  {
    path: "/price-type/form",
    name: "price-type-form",
    component: DynamicForm,
    props: {
      schemaEndpoint: "/api/schema/pricetype/",
      apiEndpoint: "/api/pricetypes/",
      formTitle: "Create Price Type",
      redirectAfterSave: "/price-types",
      readOnly: false,
    },
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.add_pricetype"],
    },
  },
  {
    path: "/price-type/view/:id",
    name: "price-type-view",
    component: DynamicForm,
    props: (route) => ({
      schemaEndpoint: "/api/schema/pricetype/",
      apiEndpoint: "/api/pricetypes/",
      objectId: route.params.id,
      formTitle: "View Price Type",
      redirectAfterSave: "/price-types",
      readOnly: true,
    }),
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.view_pricetype"],
    },
  },
  {
    path: "/price-type/edit/:id",
    name: "price-type-edit",
    component: DynamicForm,
    props: (route) => ({
      schemaEndpoint: "/api/schema/pricetype/",
      apiEndpoint: "/api/pricetypes/",
      objectId: route.params.id,
      formTitle: "Edit Price Type",
      redirectAfterSave: "/price-types",
      readOnly: false,
    }),
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.change_pricetype"],
    },
  },
  {
    path: "/products",
    name: "product-list",
    component: ProductListView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.view_product"],
    },
    props: true,
  },
  {
    path: "/serialized-items",
    name: "serialized-item-list",
    component: SerializedItemListView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.view_serializeditem"],
    },
  },
  {
    path: "/serialized-items/form",
    redirect: { name: "serialized-item-list" },
    // Deshabilitado: Serialized Items solo se agregan desde el modal en transacciones.
    // {
    //   name: 'serialized-item-form',
    //   component: SerializedItemForm,
    //   meta: { requiresAuth: true, requiredPermissions: ['appinventory.add_serializeditem'] },
    // },
  },
  {
    path: "/serialized-items/view/:id",
    name: "serialized-item-view",
    component: SerializedItemForm,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.view_serializeditem"],
    },
  },
  {
    path: "/serialized-items/edit/:id",
    name: "serialized-item-edit",
    component: SerializedItemForm,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.change_serializeditem"],
    },
  },
  {
    path: "/products/form",
    name: "product-form",
    component: ProductForm,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.add_product"],
    },
    props: true,
  },
  {
    path: "/products/view/:id",
    name: "product-view",
    component: ProductForm,
    props: (route) => ({ objectId: route.params.id }), // así lo pasas como prop
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.view_product"],
    },
  },
  {
    path: "/products/edit/:id",
    name: "product-edit",
    component: ProductForm,
    props: (route) => ({ objectId: route.params.id }), // también aquí
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.change_product"],
    },
  },

  // ───────────────────────────────────────────────────────────
  // PARTIES MODULE (Builder, Job, House Model)
  // ───────────────────────────────────────────────────────────

  // Builder routes
  {
    path: "/builders",
    name: "builder-list",
    component: BuilderView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["ctrctsapp.view_builder"],
    },
  },
  {
    path: "/builder/form",
    name: "builder-form",
    component: BuilderFormView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["ctrctsapp.add_builder"],
    },
  },
  {
    path: "/builder/view/:id",
    name: "builder-view",
    component: BuilderFormView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["ctrctsapp.view_builder"],
    },
  },
  {
    path: "/builder/edit/:id",
    name: "builder-edit",
    component: BuilderFormView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["ctrctsapp.change_builder"],
    },
  },

  // Job routes
  {
    path: "/jobs",
    name: "job-list",
    component: JobView,
    meta: { requiresAuth: true, requiredPermissions: ["ctrctsapp.view_job"] },
  },
  {
    path: "/job/form",
    name: "job-form",
    component: JobFormView,
    meta: { requiresAuth: true, requiredPermissions: ["ctrctsapp.add_job"] },
  },
  {
    path: "/job/view/:id",
    name: "job-view",
    component: JobFormView,
    meta: { requiresAuth: true, requiredPermissions: ["ctrctsapp.view_job"] },
  },
  {
    path: "/job/edit/:id",
    name: "job-edit",
    component: JobFormView,
    meta: { requiresAuth: true, requiredPermissions: ["ctrctsapp.change_job"] },
  },

  // House Model routes
  {
    path: "/house-models",
    name: "house-model-list",
    component: HouseModelView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["ctrctsapp.view_housemodel"],
    },
  },
  {
    path: "/house-model/form",
    name: "house-model-form",
    component: HouseModelFormView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["ctrctsapp.add_housemodel"],
    },
  },
  {
    path: "/house-model/view/:id",
    name: "house-model-view",
    component: HouseModelFormView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["ctrctsapp.view_housemodel"],
    },
  },
  {
    path: "/house-model/edit/:id",
    name: "house-model-edit",
    component: HouseModelFormView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["ctrctsapp.change_housemodel"],
    },
  },

  // ───────────────────────────────────────────────────────────
  // CREWS AND FLEET MODULE
  // ───────────────────────────────────────────────────────────
  {
    path: "/crews/categories",
    name: "crew-categories",
    component: CategoryListView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["crewsapp.view_category"],
    },
  },
  {
    path: "/crews/categories/form",
    name: "crew-category-form",
    component: CategoryForm,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["crewsapp.add_category"],
    },
  },
  {
    path: "/crews/categories/view/:id",
    name: "crew-category-view",
    component: CategoryForm,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["crewsapp.view_category"],
    },
  },
  {
    path: "/crews/categories/edit/:id",
    name: "crew-category-edit",
    component: CategoryForm,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["crewsapp.change_category"],
    },
  },
  {
    path: "/crews",
    name: "crew-list",
    component: CrewListView,
    meta: { requiresAuth: true, requiredPermissions: ["crewsapp.view_crew"] },
  },
  {
    path: "/crews/form",
    name: "crew-form",
    component: CrewForm,
    meta: { requiresAuth: true, requiredPermissions: ["crewsapp.add_crew"] },
  },
  {
    path: "/crews/view/:id",
    name: "crew-view",
    component: CrewForm,
    meta: { requiresAuth: true, requiredPermissions: ["crewsapp.view_crew"] },
  },
  {
    path: "/crews/edit/:id",
    name: "crew-edit",
    component: CrewForm,
    meta: { requiresAuth: true, requiredPermissions: ["crewsapp.change_crew"] },
  },
  {
    path: "/crews/absence-reasons",
    name: "absence-reasons",
    component: AbsenceReasonListView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appschedule.view_absencereason"],
    },
  },
  {
    path: "/crews/absence-reasons/form",
    name: "absence-reason-form",
    component: AbsenceReasonForm,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appschedule.add_absencereason"],
    },
  },
  {
    path: "/crews/absence-reasons/view/:id",
    name: "absence-reason-view",
    component: AbsenceReasonForm,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appschedule.view_absencereason"],
    },
  },
  {
    path: "/crews/absence-reasons/edit/:id",
    name: "absence-reason-edit",
    component: AbsenceReasonForm,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appschedule.change_absencereason"],
    },
  },
  {
    path: "/crews/trucks",
    name: "crew-trucks",
    component: TruckListView,
    meta: { requiresAuth: true, requiredPermissions: ["crewsapp.view_truck"] },
  },
  {
    path: "/crews/trucks/form",
    name: "crew-truck-form",
    component: TruckForm,
    meta: { requiresAuth: true, requiredPermissions: ["crewsapp.add_truck"] },
  },
  {
    path: "/crews/trucks/view/:id",
    name: "crew-truck-view",
    component: TruckForm,
    meta: { requiresAuth: true, requiredPermissions: ["crewsapp.view_truck"] },
  },
  {
    path: "/crews/trucks/edit/:id",
    name: "crew-truck-edit",
    component: TruckForm,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["crewsapp.change_truck"],
    },
  },
  {
    path: "/crews/truck-assignments",
    name: "crew-truck-assignments",
    component: TruckAssignmentListView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["crewsapp.view_truckassignment"],
    },
  },
  {
    path: "/crews/truck-assignments/form",
    name: "crew-truck-assignment-form",
    component: TruckAssignmentForm,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["crewsapp.add_truckassignment"],
    },
  },
  {
    path: "/crews/truck-assignments/view/:id",
    name: "crew-truck-assignment-view",
    component: TruckAssignmentForm,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["crewsapp.view_truckassignment"],
    },
  },
  {
    path: "/crews/truck-assignments/edit/:id",
    name: "crew-truck-assignment-edit",
    component: TruckAssignmentForm,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["crewsapp.change_truckassignment"],
    },
  },

  // ───────────────────────────────────────────────────────────
  // TRANSACTIONS MODULE
  // ───────────────────────────────────────────────────────────

  {
    path: "/inventory-master-data-setup",
    name: "inventory-master-data-setup",
    component: InventoryMasterDataSetupView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appinventory.view_product"],
    },
  },
  {
    path: "/document-types",
    name: "document-types",
    component: DocTypeListView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["apptransactions.view_documenttype"],
    },
  },
  {
    path: "/document-types/form",
    name: "document-types-form",
    component: DocTypeForm,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["apptransactions.add_documenttype"],
    },
  },
  {
    path: "/user-permissions",
    name: "user-permissions",
    component: UserPermissionsHub,
    meta: {
      requiresAuth: true,
      requiresStaff: true,
      requiredPermissions: [],
    },
  },
  {
    path: "/user-permissions/users/new",
    name: "user-permissions-user-new",
    component: UserAdminForm,
    meta: {
      requiresAuth: true,
      requiresStaff: true,
      requiredPermissions: [],
    },
  },
  {
    path: "/user-permissions/users/:id",
    name: "user-permissions-user-detail",
    component: UserAdminForm,
    meta: {
      requiresAuth: true,
      requiresStaff: true,
      requiredPermissions: [],
    },
  },
  {
    path: "/user-permissions/users/:id/edit",
    name: "user-permissions-user-edit",
    component: UserAdminForm,
    meta: {
      requiresAuth: true,
      requiresStaff: true,
      requiredPermissions: [],
    },
  },
  {
    path: "/user-permissions/groups/new",
    name: "user-permissions-group-new",
    component: GroupAdminForm,
    meta: {
      requiresAuth: true,
      requiresStaff: true,
      requiredPermissions: [],
    },
  },
  {
    path: "/user-permissions/groups/:id",
    name: "user-permissions-group-detail",
    component: GroupAdminForm,
    meta: {
      requiresAuth: true,
      requiresStaff: true,
      requiredPermissions: [],
    },
  },
  {
    path: "/user-permissions/groups/:id/edit",
    name: "user-permissions-group-edit",
    component: GroupAdminForm,
    meta: {
      requiresAuth: true,
      requiresStaff: true,
      requiredPermissions: [],
    },
  },
  {
    path: "/party-types",
    name: "party-types",
    component: PartyTypeListView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["apptransactions.view_partytype"],
    },
  },
  {
    path: "/party-types/form",
    name: "party-types-form",
    component: PartyTypeForm,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["apptransactions.add_partytype"],
    },
  },
  {
    path: "/party-categories",
    name: "party-categories",
    component: PartyCategoryListView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["apptransactions.view_partycategory"],
    },
  },
  {
    path: "/party-categories/form",
    name: "party-categories-form",
    component: PartyCategoryForm,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["apptransactions.add_partycategory"],
    },
  },
  {
    path: "/work-order-status",
    name: "work-order-status-monitor",
    component: WorkOrderStatusMonitorView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appschedule.view_event"],
    },
  },
  {
    path: "/work-order-workflow",
    name: "work-order-workflow",
    component: WorkOrderWorkflowView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["appschedule.view_workorderstatus"],
    },
  },
  {
    path: "/transactions/form",
    name: "transactions-form",
    component: TransactionForm,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["apptransactions.add_document"],
    },
  },
  {
    path: "/transactions",
    name: "transactions",
    component: TransactionListView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["apptransactions.view_document"],
    },
  },
  {
    path: "/work-accounts",
    name: "work-accounts",
    component: WorkAccountListView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["apptransactions.view_workaccount"],
    },
  },
  {
    path: "/work-accounts/viewer",
    name: "work-order-viewer-general",
    component: WorkOrderViewerView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["apptransactions.view_workaccount"],
    },
  },
  {
    path: "/work-accounts/:id/view",
    name: "work-order-viewer",
    component: WorkOrderViewerView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["apptransactions.view_workaccount"],
    },
  },
  {
    path: "/work-accounts/form",
    name: "work-accounts-form",
    component: WorkAccountSelect,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["apptransactions.add_workaccount"],
    },
  },
  {
    path: "/work-accounts/:workAccountId/orders/:eventId/missing-material",
    name: "missing-material",
    component: MissingMaterialView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["apptransactions.add_document"],
    },
  },
  {
    path: "/material-requests",
    name: "material-requests",
    component: MaterialRequestListView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["apptransactions.view_document"],
    },
  },
  {
    path: "/material-requests/:id",
    name: "material-request-detail",
    component: MaterialRequestDetailView,
    meta: {
      requiresAuth: true,
      requiredPermissions: ["apptransactions.view_document"],
    },
  },
  {
    path: "/:pathMatch(.*)*",
    name: "not-found",
    component: () => import("@/views/NotFoundView.vue"),
    meta: {
      hideNavbar: true,
      hideFooter: true,
      requiresAuth: false,
    },
  },
];

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes,
});

const PUBLIC_ROUTE_NAMES = new Set([
  "onboarding",
  "onboarding-verify",
  "login",
  "reset_password",
  "reset_password_confirm",
  "about",
  "not-found",
]);

router.beforeEach(async (to, from, next) => {
  const userPermissions = JSON.parse(
    localStorage.getItem("userPermissions") || "[]"
  );

  // Public surfaces (login, onboarding, reset, about, 404) — no JWT required.
  if (PUBLIC_ROUTE_NAMES.has(to.name)) {
    next();
    return;
  }

  const requiresAuth = to.matched.some(
    (record) => record.meta.requiresAuth === true
  );

  if (!requiresAuth) {
    // Explicitly public meta, or unknown — never render the app shell for guests.
    if (
      to.matched.length > 0 &&
      to.matched.every((record) => record.meta.requiresAuth === false)
    ) {
      next();
      return;
    }
    next({ name: "not-found", replace: true });
    return;
  }

  let access = null;
  try {
    access = await authService.ensureAccess();
  } catch (_) {
    access = null;
  }

  // No usable JWT → always login (ignore stale jr_session alone).
  if (!access) {
    next({ name: "login", query: { redirect: to.fullPath } });
    return;
  }

  try {
    const response = await axios.get("/api/auth/validate/");

    if (response.data.valid) {
      const requiredPermissions = to.meta.requiredPermissions || [];
      const userPermissionsArray = userPermissions.permissions || [];
      const userPermissionsSet = new Set(userPermissionsArray);

      const hasPermission =
        requiredPermissions.length === 0 ||
        requiredPermissions.every((permission) =>
          userPermissionsSet.has(permission)
        );

      if (hasPermission) {
        const requiresStaff = to.matched.some((r) => r.meta.requiresStaff);
        if (requiresStaff) {
          let staffOk = useAuthStore().isStaff();
          if (!staffOk) {
            try {
              const me = await axios.get("/api/auth/me/");
              staffOk = !!me.data?.is_staff;
              useAuthStore().setStaff(staffOk);
            } catch (_) {
              staffOk = false;
            }
          }
          if (!staffOk) {
            alert("Staff access is required for User permissions.");
            next(false);
            return;
          }
        }
        const accessExempt = to.matched.some(
          (r) => r.meta.billingExempt || r.meta.tenantAccessExempt
        );
        if (!accessExempt) {
          try {
            const billing = await fetchBillingStatus();
            if (billing.tenant_active === false) {
              next({ name: "account-suspended" });
              return;
            }
            if (!billing.access_allowed) {
              next({ name: "billing", query: { reason: billing.access_reason } });
              return;
            }
          } catch (billingErr) {
            if (billingErr.response?.status === 403
              && billingErr.response?.data?.code === "tenant_inactive") {
              next({ name: "account-suspended" });
              return;
            }
            if (billingErr.response?.status === 402) {
              next({ name: "billing" });
              return;
            }
          }
        }
        next();
      } else {
        alert("You do not have permission to access this page");
        next(false);
      }
    } else {
      useAuthStore().clearSession();
      next({ name: "login", query: { redirect: to.fullPath } });
    }
  } catch (error) {
    console.error("Error validating token:", error);
    useAuthStore().clearSession();
    next({ name: "login", query: { redirect: to.fullPath } });
  }
});

export default router;
