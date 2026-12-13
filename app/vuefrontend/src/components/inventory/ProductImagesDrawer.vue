<template>
  <JRDrawer
    class="jr-product-images-drawer"
    :visible="visible"
    :header="header"
    position="right"
    @update:visible="$emit('update:visible', $event)">
    <ProductBrandImages
      v-if="productId"
      :product-id="productId"
      :readonly="readonly"
      @changed="$emit('changed')" />
  </JRDrawer>
</template>

<script>
import ProductBrandImages from "@components/inventory/ProductBrandImages.vue";
import { JRDrawer } from "@ui";

export default {
  name: "ProductImagesDrawer",
  components: {
    ProductBrandImages,
    JRDrawer,
  },
  props: {
    visible: {
      type: Boolean,
      default: false,
    },
    header: {
      type: String,
      default: "",
    },
    productId: {
      type: [Number, String],
      default: null,
    },
    readonly: {
      type: Boolean,
      default: false,
    },
  },
  emits: ["update:visible", "changed"],
};
</script>

<style>
/* Portal to body — half viewport on PC/laptop so the list stays visible. */
.p-drawer.jr-product-images-drawer {
  width: min(50vw, 36rem);
}

@media (max-width: 767.98px) {
  .p-drawer.jr-product-images-drawer {
    width: 100vw;
    max-width: 100vw;
  }
}
</style>
