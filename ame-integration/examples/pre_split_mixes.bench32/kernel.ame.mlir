#map = affine_map<(d0, d1) -> (d0, d1)>
#map1 = affine_map<(d0, d1) -> (d1)>
#map2 = affine_map<(d0, d1) -> ()>
module {
  func.func @mhc_pre_split_mixes_fwd_kernel(%arg0: memref<?x24xf32>, %arg1: memref<3xf32>, %arg2: memref<24xf32>, %arg3: memref<?x4xf32>, %arg4: memref<?x4xf32>, %arg5: memref<?x16xf32>) attributes {llvm.emit_c_interface} {
    %c16 = arith.constant 16 : index
    %c4 = arith.constant 4 : index
    %c24 = arith.constant 24 : index
    %c32 = arith.constant 32 : index
    %c2 = arith.constant 2 : index
    %cst = arith.constant 2.000000e+00 : f32
    %cst_0 = arith.constant 0.00999999977 : f32
    %cst_1 = arith.constant 1.000000e+00 : f32
    %cst_2 = arith.constant 0.000000e+00 : f32
    %c1 = arith.constant 1 : index
    %c32_i32 = arith.constant 32 : i32
    %c31_i32 = arith.constant 31 : i32
    %c0 = arith.constant 0 : index
    %alloca = memref.alloca() : memref<32x16xf32>
    %alloca_3 = memref.alloca() : memref<32x4xf32>
    %alloca_4 = memref.alloca() : memref<32x4xf32>
    %alloca_5 = memref.alloca() : memref<32x24xf32>
    %dim = memref.dim %arg0, %c0 : memref<?x24xf32>
    %0 = arith.index_cast %dim : index to i32
    %1 = arith.addi %0, %c31_i32 : i32
    %2 = arith.floordivsi %1, %c32_i32 : i32
    %3 = arith.index_cast %2 : i32 to index
    scf.for %arg6 = %c0 to %3 step %c1 {
      linalg.fill ins(%cst_2 : f32) outs(%alloca_5 : memref<32x24xf32>)
      linalg.fill ins(%cst_2 : f32) outs(%alloca_4 : memref<32x4xf32>)
      linalg.fill ins(%cst_2 : f32) outs(%alloca_3 : memref<32x4xf32>)
      linalg.fill ins(%cst_2 : f32) outs(%alloca : memref<32x16xf32>)
      scf.for %arg7 = %c0 to %c32 step %c1 {
        scf.for %arg8 = %c0 to %c24 step %c1 {
          %10 = arith.index_cast %arg6 : index to i32
          %11 = arith.muli %10, %c32_i32 : i32
          %12 = arith.index_cast %11 : i32 to index
          %13 = arith.addi %arg7, %12 : index
          %14 = arith.cmpi sge, %arg7, %c0 : index
          %15 = arith.cmpi slt, %arg7, %c32 : index
          %16 = arith.andi %14, %15 : i1
          %17 = arith.cmpi sge, %arg8, %c0 : index
          %18 = arith.andi %16, %17 : i1
          %19 = arith.cmpi slt, %arg8, %c24 : index
          %20 = arith.andi %18, %19 : i1
          scf.if %20 {
            %21 = arith.cmpi sge, %13, %c0 : index
            %22 = arith.cmpi slt, %13, %dim : index
            %23 = arith.andi %21, %22 : i1
            %24 = arith.andi %23, %17 : i1
            %25 = arith.andi %24, %19 : i1
            %26 = scf.if %25 -> (f32) {
              %27 = memref.load %arg0[%13, %arg8] : memref<?x24xf32>
              scf.yield %27 : f32
            } else {
              scf.yield %cst_2 : f32
            }
            memref.store %26, %alloca_5[%arg7, %arg8] : memref<32x24xf32>
          }
        }
      }
      %subview = memref.subview %alloca_5[0, 0] [32, 4] [1, 1] : memref<32x24xf32> to memref<32x4xf32, strided<[24, 1]>>
      %subview_6 = memref.subview %arg2[0] [4] [1] : memref<24xf32> to memref<4xf32, strided<[1]>>
      %4 = memref.load %arg1[%c0] : memref<3xf32>
      linalg.generic {indexing_maps = [#map, #map1, #map2, #map], iterator_types = ["parallel", "parallel"]} ins(%subview, %subview_6, %4 : memref<32x4xf32, strided<[24, 1]>>, memref<4xf32, strided<[1]>>, f32) outs(%alloca_4 : memref<32x4xf32>) {
      ^bb0(%in: f32, %in_18: f32, %in_19: f32, %out: f32):
        %10 = arith.mulf %in, %in_19 : f32
        %11 = arith.addf %10, %in_18 : f32
        %12 = arith.subf %cst_2, %11 : f32
        %13 = math.exp %12 : f32
        %14 = arith.addf %13, %cst_1 : f32
        %15 = arith.divf %cst_1, %14 : f32
        %16 = arith.addf %15, %cst_0 : f32
        linalg.yield %16 : f32
      }
      %subview_7 = memref.subview %alloca_5[0, 4] [32, 4] [1, 1] : memref<32x24xf32> to memref<32x4xf32, strided<[24, 1], offset: 4>>
      %subview_8 = memref.subview %arg2[4] [4] [1] : memref<24xf32> to memref<4xf32, strided<[1], offset: 4>>
      %5 = memref.load %arg1[%c1] : memref<3xf32>
      linalg.generic {indexing_maps = [#map, #map1, #map2, #map], iterator_types = ["parallel", "parallel"]} ins(%subview_7, %subview_8, %5 : memref<32x4xf32, strided<[24, 1], offset: 4>>, memref<4xf32, strided<[1], offset: 4>>, f32) outs(%alloca_3 : memref<32x4xf32>) {
      ^bb0(%in: f32, %in_18: f32, %in_19: f32, %out: f32):
        %10 = arith.mulf %in, %in_19 : f32
        %11 = arith.addf %10, %in_18 : f32
        %12 = arith.subf %cst_2, %11 : f32
        %13 = math.exp %12 : f32
        %14 = arith.addf %13, %cst_1 : f32
        %15 = arith.divf %cst_1, %14 : f32
        %16 = arith.mulf %15, %cst : f32
        linalg.yield %16 : f32
      }
      %subview_9 = memref.subview %alloca_5[0, 8] [32, 16] [1, 1] : memref<32x24xf32> to memref<32x16xf32, strided<[24, 1], offset: 8>>
      %subview_10 = memref.subview %arg2[8] [16] [1] : memref<24xf32> to memref<16xf32, strided<[1], offset: 8>>
      %6 = memref.load %arg1[%c2] : memref<3xf32>
      %c0_11 = arith.constant 0 : index
      %c1_12 = arith.constant 1 : index
      %c4_13 = arith.constant 4 : index
      %c0_14 = arith.constant 0 : index
      %dim_15 = memref.dim %alloca, %c0_14 : memref<32x16xf32>
      %c1_16 = arith.constant 1 : index
      %dim_17 = memref.dim %alloca, %c1_16 : memref<32x16xf32>
      %c0_i64 = arith.constant 0 : i64
      %c1_i64 = arith.constant 1 : i64
      %7 = ame.acquire %c0_i64 : (i64) -> i64
      %8 = arith.andi %7, %c1_i64 : i64
      %9 = arith.cmpi ne, %8, %c0_i64 : i64
      scf.if %9 {
        %10 = llvm.intr.stacksave : !llvm.ptr
        %alloca_18 = memref.alloca() : memref<4x4xf32>
        %intptr = memref.extract_aligned_pointer_as_index %alloca_18 : memref<4x4xf32> -> index
        %11 = arith.index_cast %intptr : index to i64
        %12 = llvm.inttoptr %11 : i64 to !llvm.ptr
        %c4_19 = arith.constant 4 : index
        scf.for %arg7 = %c0_11 to %dim_15 step %c4_13 {
          scf.for %arg8 = %c0_11 to %dim_17 step %c4_19 {
            %cst_20 = arith.constant 0.000000e+00 : f32
            scf.for %arg9 = %c0_11 to %c4_13 step %c1_12 {
              scf.for %arg10 = %c0_11 to %c4_13 step %c1_12 {
                %28 = arith.addi %arg7, %arg9 : index
                %29 = arith.addi %arg8, %arg10 : index
                %30 = arith.cmpi ult, %28, %dim_15 : index
                %31 = arith.cmpi ult, %29, %dim_17 : index
                %32 = arith.andi %30, %31 : i1
                %33 = scf.if %32 -> (f32) {
                  %35 = memref.load %subview_9[%28, %29] : memref<32x16xf32, strided<[24, 1], offset: 8>>
                  scf.yield %35 : f32
                } else {
                  scf.yield %cst_20 : f32
                }
                %c0_27 = arith.constant 0 : index
                %34 = arith.addi %arg9, %c0_27 : index
                memref.store %33, %alloca_18[%34, %arg10] : memref<4x4xf32>
              }
            }
            %c540016928_i64 = arith.constant 540016928 : i64
            %13 = llvm.mlir.undef : !llvm.target<"riscv.ztt.matrix", f32, 4, 4>
            %14 = ame.msettyp %13, %c540016928_i64 : (!llvm.target<"riscv.ztt.matrix", f32, 4, 4>, i64) -> !llvm.target<"riscv.ztt.matrix", f32, 4, 4>
            %15 = ame.mls.rm %14, %12 : (!llvm.target<"riscv.ztt.matrix", f32, 4, 4>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", f32, 4, 4>
            %cst_21 = arith.constant 0.000000e+00 : f32
            scf.for %arg9 = %c0_11 to %c4_13 step %c1_12 {
              scf.for %arg10 = %c0_11 to %c4_13 step %c1_12 {
                %28 = arith.addi %arg7, %arg9 : index
                %29 = arith.addi %arg8, %arg10 : index
                %30 = arith.cmpi ult, %28, %dim_15 : index
                %31 = arith.cmpi ult, %29, %dim_17 : index
                %32 = arith.andi %30, %31 : i1
                %33 = scf.if %32 -> (f32) {
                  %35 = memref.load %subview_10[%29] : memref<16xf32, strided<[1], offset: 8>>
                  scf.yield %35 : f32
                } else {
                  scf.yield %cst_21 : f32
                }
                %c0_27 = arith.constant 0 : index
                %34 = arith.addi %arg9, %c0_27 : index
                memref.store %33, %alloca_18[%34, %arg10] : memref<4x4xf32>
              }
            }
            %c540016928_i64_22 = arith.constant 540016928 : i64
            %16 = llvm.mlir.undef : !llvm.target<"riscv.ztt.matrix", f32, 4, 4>
            %17 = ame.msettyp %16, %c540016928_i64_22 : (!llvm.target<"riscv.ztt.matrix", f32, 4, 4>, i64) -> !llvm.target<"riscv.ztt.matrix", f32, 4, 4>
            %18 = ame.mls.rm %17, %12 : (!llvm.target<"riscv.ztt.matrix", f32, 4, 4>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", f32, 4, 4>
            %cst_23 = arith.constant 0.000000e+00 : f32
            scf.for %arg9 = %c0_11 to %c4_13 step %c1_12 {
              scf.for %arg10 = %c0_11 to %c4_13 step %c1_12 {
                %28 = arith.addi %arg7, %arg9 : index
                %29 = arith.addi %arg8, %arg10 : index
                %30 = arith.cmpi ult, %28, %dim_15 : index
                %31 = arith.cmpi ult, %29, %dim_17 : index
                %32 = arith.andi %30, %31 : i1
                %33 = scf.if %32 -> (f32) {
                  scf.yield %6 : f32
                } else {
                  scf.yield %cst_23 : f32
                }
                %c0_27 = arith.constant 0 : index
                %34 = arith.addi %arg9, %c0_27 : index
                memref.store %33, %alloca_18[%34, %arg10] : memref<4x4xf32>
              }
            }
            %c540016928_i64_24 = arith.constant 540016928 : i64
            %19 = llvm.mlir.undef : !llvm.target<"riscv.ztt.matrix", f32, 4, 4>
            %20 = ame.msettyp %19, %c540016928_i64_24 : (!llvm.target<"riscv.ztt.matrix", f32, 4, 4>, i64) -> !llvm.target<"riscv.ztt.matrix", f32, 4, 4>
            %21 = ame.mls.rm %20, %12 : (!llvm.target<"riscv.ztt.matrix", f32, 4, 4>, !llvm.ptr) -> !llvm.target<"riscv.ztt.matrix", f32, 4, 4>
            %c540016928_i64_25 = arith.constant 540016928 : i64
            %22 = llvm.mlir.undef : !llvm.target<"riscv.ztt.matrix", f32, 4, 4>
            %23 = ame.msettyp %22, %c540016928_i64_25 : (!llvm.target<"riscv.ztt.matrix", f32, 4, 4>, i64) -> !llvm.target<"riscv.ztt.matrix", f32, 4, 4>
            %24 = ame.mmul.ew %23, %15, %21 : (!llvm.target<"riscv.ztt.matrix", f32, 4, 4>, !llvm.target<"riscv.ztt.matrix", f32, 4, 4>, !llvm.target<"riscv.ztt.matrix", f32, 4, 4>) -> !llvm.target<"riscv.ztt.matrix", f32, 4, 4>
            %c540016928_i64_26 = arith.constant 540016928 : i64
            %25 = llvm.mlir.undef : !llvm.target<"riscv.ztt.matrix", f32, 4, 4>
            %26 = ame.msettyp %25, %c540016928_i64_26 : (!llvm.target<"riscv.ztt.matrix", f32, 4, 4>, i64) -> !llvm.target<"riscv.ztt.matrix", f32, 4, 4>
            %27 = ame.madd.ew %26, %24, %18 : (!llvm.target<"riscv.ztt.matrix", f32, 4, 4>, !llvm.target<"riscv.ztt.matrix", f32, 4, 4>, !llvm.target<"riscv.ztt.matrix", f32, 4, 4>) -> !llvm.target<"riscv.ztt.matrix", f32, 4, 4>
            ame.mss.rm %27, %12 : (!llvm.target<"riscv.ztt.matrix", f32, 4, 4>, !llvm.ptr) -> ()
            scf.for %arg9 = %c0_11 to %c4_13 step %c1_12 {
              scf.for %arg10 = %c0_11 to %c4_13 step %c1_12 {
                %28 = arith.addi %arg7, %arg9 : index
                %29 = arith.addi %arg8, %arg10 : index
                %30 = arith.cmpi ult, %28, %dim_15 : index
                %31 = arith.cmpi ult, %29, %dim_17 : index
                %32 = arith.andi %30, %31 : i1
                scf.if %32 {
                  %c0_27 = arith.constant 0 : index
                  %33 = arith.addi %arg9, %c0_27 : index
                  %34 = memref.load %alloca_18[%33, %arg10] : memref<4x4xf32>
                  memref.store %34, %alloca[%28, %29] : memref<32x16xf32>
                }
              }
            }
          }
        }
        llvm.intr.stackrestore %10 : !llvm.ptr
        ame.release : () -> ()
      } else {
        scf.for %arg7 = %c0_11 to %dim_15 step %c1_12 {
          scf.for %arg8 = %c0_11 to %dim_17 step %c1_12 {
            %10 = memref.load %subview_9[%arg7, %arg8] : memref<32x16xf32, strided<[24, 1], offset: 8>>
            %11 = memref.load %subview_10[%arg8] : memref<16xf32, strided<[1], offset: 8>>
            %12 = arith.mulf %10, %6 : f32
            %13 = arith.addf %12, %11 : f32
            memref.store %13, %alloca[%arg7, %arg8] : memref<32x16xf32>
          }
        }
      }
      scf.for %arg7 = %c0 to %c32 step %c1 {
        scf.for %arg8 = %c0 to %c4 step %c1 {
          %10 = arith.index_cast %arg6 : index to i32
          %11 = arith.muli %10, %c32_i32 : i32
          %12 = arith.index_cast %11 : i32 to index
          %13 = arith.addi %arg7, %12 : index
          %14 = arith.cmpi sge, %13, %c0 : index
          %15 = arith.cmpi slt, %13, %dim : index
          %16 = arith.andi %14, %15 : i1
          %17 = arith.cmpi sge, %arg8, %c0 : index
          %18 = arith.andi %16, %17 : i1
          %19 = arith.cmpi slt, %arg8, %c4 : index
          %20 = arith.andi %18, %19 : i1
          scf.if %20 {
            %21 = arith.cmpi sge, %arg7, %c0 : index
            %22 = arith.cmpi slt, %arg7, %c32 : index
            %23 = arith.andi %21, %22 : i1
            %24 = arith.andi %23, %17 : i1
            %25 = arith.andi %24, %19 : i1
            %26 = scf.if %25 -> (f32) {
              %27 = memref.load %alloca_4[%arg7, %arg8] : memref<32x4xf32>
              scf.yield %27 : f32
            } else {
              scf.yield %cst_2 : f32
            }
            memref.store %26, %arg3[%13, %arg8] : memref<?x4xf32>
          }
        }
      }
      scf.for %arg7 = %c0 to %c32 step %c1 {
        scf.for %arg8 = %c0 to %c4 step %c1 {
          %10 = arith.index_cast %arg6 : index to i32
          %11 = arith.muli %10, %c32_i32 : i32
          %12 = arith.index_cast %11 : i32 to index
          %13 = arith.addi %arg7, %12 : index
          %14 = arith.cmpi sge, %13, %c0 : index
          %15 = arith.cmpi slt, %13, %dim : index
          %16 = arith.andi %14, %15 : i1
          %17 = arith.cmpi sge, %arg8, %c0 : index
          %18 = arith.andi %16, %17 : i1
          %19 = arith.cmpi slt, %arg8, %c4 : index
          %20 = arith.andi %18, %19 : i1
          scf.if %20 {
            %21 = arith.cmpi sge, %arg7, %c0 : index
            %22 = arith.cmpi slt, %arg7, %c32 : index
            %23 = arith.andi %21, %22 : i1
            %24 = arith.andi %23, %17 : i1
            %25 = arith.andi %24, %19 : i1
            %26 = scf.if %25 -> (f32) {
              %27 = memref.load %alloca_3[%arg7, %arg8] : memref<32x4xf32>
              scf.yield %27 : f32
            } else {
              scf.yield %cst_2 : f32
            }
            memref.store %26, %arg4[%13, %arg8] : memref<?x4xf32>
          }
        }
      }
      scf.for %arg7 = %c0 to %c32 step %c1 {
        scf.for %arg8 = %c0 to %c16 step %c1 {
          %10 = arith.index_cast %arg6 : index to i32
          %11 = arith.muli %10, %c32_i32 : i32
          %12 = arith.index_cast %11 : i32 to index
          %13 = arith.addi %arg7, %12 : index
          %14 = arith.cmpi sge, %13, %c0 : index
          %15 = arith.cmpi slt, %13, %dim : index
          %16 = arith.andi %14, %15 : i1
          %17 = arith.cmpi sge, %arg8, %c0 : index
          %18 = arith.andi %16, %17 : i1
          %19 = arith.cmpi slt, %arg8, %c16 : index
          %20 = arith.andi %18, %19 : i1
          scf.if %20 {
            %21 = arith.cmpi sge, %arg7, %c0 : index
            %22 = arith.cmpi slt, %arg7, %c32 : index
            %23 = arith.andi %21, %22 : i1
            %24 = arith.andi %23, %17 : i1
            %25 = arith.andi %24, %19 : i1
            %26 = scf.if %25 -> (f32) {
              %27 = memref.load %alloca[%arg7, %arg8] : memref<32x16xf32>
              scf.yield %27 : f32
            } else {
              scf.yield %cst_2 : f32
            }
            memref.store %26, %arg5[%13, %arg8] : memref<?x16xf32>
          }
        }
      }
    }
    return
  }
}

