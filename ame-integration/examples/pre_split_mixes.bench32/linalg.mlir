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
          %7 = arith.index_cast %arg6 : index to i32
          %8 = arith.muli %7, %c32_i32 : i32
          %9 = arith.index_cast %8 : i32 to index
          %10 = arith.addi %arg7, %9 : index
          %11 = arith.cmpi sge, %arg7, %c0 : index
          %12 = arith.cmpi slt, %arg7, %c32 : index
          %13 = arith.andi %11, %12 : i1
          %14 = arith.cmpi sge, %arg8, %c0 : index
          %15 = arith.andi %13, %14 : i1
          %16 = arith.cmpi slt, %arg8, %c24 : index
          %17 = arith.andi %15, %16 : i1
          scf.if %17 {
            %18 = arith.cmpi sge, %10, %c0 : index
            %19 = arith.cmpi slt, %10, %dim : index
            %20 = arith.andi %18, %19 : i1
            %21 = arith.andi %20, %14 : i1
            %22 = arith.andi %21, %16 : i1
            %23 = scf.if %22 -> (f32) {
              %24 = memref.load %arg0[%10, %arg8] : memref<?x24xf32>
              scf.yield %24 : f32
            } else {
              scf.yield %cst_2 : f32
            }
            memref.store %23, %alloca_5[%arg7, %arg8] : memref<32x24xf32>
          }
        }
      }
      %subview = memref.subview %alloca_5[0, 0] [32, 4] [1, 1] : memref<32x24xf32> to memref<32x4xf32, strided<[24, 1]>>
      %subview_6 = memref.subview %arg2[0] [4] [1] : memref<24xf32> to memref<4xf32, strided<[1]>>
      %4 = memref.load %arg1[%c0] : memref<3xf32>
      linalg.generic {indexing_maps = [#map, #map1, #map2, #map], iterator_types = ["parallel", "parallel"]} ins(%subview, %subview_6, %4 : memref<32x4xf32, strided<[24, 1]>>, memref<4xf32, strided<[1]>>, f32) outs(%alloca_4 : memref<32x4xf32>) {
      ^bb0(%in: f32, %in_11: f32, %in_12: f32, %out: f32):
        %7 = arith.mulf %in, %in_12 : f32
        %8 = arith.addf %7, %in_11 : f32
        %9 = arith.subf %cst_2, %8 : f32
        %10 = math.exp %9 : f32
        %11 = arith.addf %10, %cst_1 : f32
        %12 = arith.divf %cst_1, %11 : f32
        %13 = arith.addf %12, %cst_0 : f32
        linalg.yield %13 : f32
      }
      %subview_7 = memref.subview %alloca_5[0, 4] [32, 4] [1, 1] : memref<32x24xf32> to memref<32x4xf32, strided<[24, 1], offset: 4>>
      %subview_8 = memref.subview %arg2[4] [4] [1] : memref<24xf32> to memref<4xf32, strided<[1], offset: 4>>
      %5 = memref.load %arg1[%c1] : memref<3xf32>
      linalg.generic {indexing_maps = [#map, #map1, #map2, #map], iterator_types = ["parallel", "parallel"]} ins(%subview_7, %subview_8, %5 : memref<32x4xf32, strided<[24, 1], offset: 4>>, memref<4xf32, strided<[1], offset: 4>>, f32) outs(%alloca_3 : memref<32x4xf32>) {
      ^bb0(%in: f32, %in_11: f32, %in_12: f32, %out: f32):
        %7 = arith.mulf %in, %in_12 : f32
        %8 = arith.addf %7, %in_11 : f32
        %9 = arith.subf %cst_2, %8 : f32
        %10 = math.exp %9 : f32
        %11 = arith.addf %10, %cst_1 : f32
        %12 = arith.divf %cst_1, %11 : f32
        %13 = arith.mulf %12, %cst : f32
        linalg.yield %13 : f32
      }
      %subview_9 = memref.subview %alloca_5[0, 8] [32, 16] [1, 1] : memref<32x24xf32> to memref<32x16xf32, strided<[24, 1], offset: 8>>
      %subview_10 = memref.subview %arg2[8] [16] [1] : memref<24xf32> to memref<16xf32, strided<[1], offset: 8>>
      %6 = memref.load %arg1[%c2] : memref<3xf32>
      linalg.generic {indexing_maps = [#map, #map1, #map2, #map], iterator_types = ["parallel", "parallel"]} ins(%subview_9, %subview_10, %6 : memref<32x16xf32, strided<[24, 1], offset: 8>>, memref<16xf32, strided<[1], offset: 8>>, f32) outs(%alloca : memref<32x16xf32>) {
      ^bb0(%in: f32, %in_11: f32, %in_12: f32, %out: f32):
        %7 = arith.mulf %in, %in_12 : f32
        %8 = arith.addf %7, %in_11 : f32
        linalg.yield %8 : f32
      }
      scf.for %arg7 = %c0 to %c32 step %c1 {
        scf.for %arg8 = %c0 to %c4 step %c1 {
          %7 = arith.index_cast %arg6 : index to i32
          %8 = arith.muli %7, %c32_i32 : i32
          %9 = arith.index_cast %8 : i32 to index
          %10 = arith.addi %arg7, %9 : index
          %11 = arith.cmpi sge, %10, %c0 : index
          %12 = arith.cmpi slt, %10, %dim : index
          %13 = arith.andi %11, %12 : i1
          %14 = arith.cmpi sge, %arg8, %c0 : index
          %15 = arith.andi %13, %14 : i1
          %16 = arith.cmpi slt, %arg8, %c4 : index
          %17 = arith.andi %15, %16 : i1
          scf.if %17 {
            %18 = arith.cmpi sge, %arg7, %c0 : index
            %19 = arith.cmpi slt, %arg7, %c32 : index
            %20 = arith.andi %18, %19 : i1
            %21 = arith.andi %20, %14 : i1
            %22 = arith.andi %21, %16 : i1
            %23 = scf.if %22 -> (f32) {
              %24 = memref.load %alloca_4[%arg7, %arg8] : memref<32x4xf32>
              scf.yield %24 : f32
            } else {
              scf.yield %cst_2 : f32
            }
            memref.store %23, %arg3[%10, %arg8] : memref<?x4xf32>
          }
        }
      }
      scf.for %arg7 = %c0 to %c32 step %c1 {
        scf.for %arg8 = %c0 to %c4 step %c1 {
          %7 = arith.index_cast %arg6 : index to i32
          %8 = arith.muli %7, %c32_i32 : i32
          %9 = arith.index_cast %8 : i32 to index
          %10 = arith.addi %arg7, %9 : index
          %11 = arith.cmpi sge, %10, %c0 : index
          %12 = arith.cmpi slt, %10, %dim : index
          %13 = arith.andi %11, %12 : i1
          %14 = arith.cmpi sge, %arg8, %c0 : index
          %15 = arith.andi %13, %14 : i1
          %16 = arith.cmpi slt, %arg8, %c4 : index
          %17 = arith.andi %15, %16 : i1
          scf.if %17 {
            %18 = arith.cmpi sge, %arg7, %c0 : index
            %19 = arith.cmpi slt, %arg7, %c32 : index
            %20 = arith.andi %18, %19 : i1
            %21 = arith.andi %20, %14 : i1
            %22 = arith.andi %21, %16 : i1
            %23 = scf.if %22 -> (f32) {
              %24 = memref.load %alloca_3[%arg7, %arg8] : memref<32x4xf32>
              scf.yield %24 : f32
            } else {
              scf.yield %cst_2 : f32
            }
            memref.store %23, %arg4[%10, %arg8] : memref<?x4xf32>
          }
        }
      }
      scf.for %arg7 = %c0 to %c32 step %c1 {
        scf.for %arg8 = %c0 to %c16 step %c1 {
          %7 = arith.index_cast %arg6 : index to i32
          %8 = arith.muli %7, %c32_i32 : i32
          %9 = arith.index_cast %8 : i32 to index
          %10 = arith.addi %arg7, %9 : index
          %11 = arith.cmpi sge, %10, %c0 : index
          %12 = arith.cmpi slt, %10, %dim : index
          %13 = arith.andi %11, %12 : i1
          %14 = arith.cmpi sge, %arg8, %c0 : index
          %15 = arith.andi %13, %14 : i1
          %16 = arith.cmpi slt, %arg8, %c16 : index
          %17 = arith.andi %15, %16 : i1
          scf.if %17 {
            %18 = arith.cmpi sge, %arg7, %c0 : index
            %19 = arith.cmpi slt, %arg7, %c32 : index
            %20 = arith.andi %18, %19 : i1
            %21 = arith.andi %20, %14 : i1
            %22 = arith.andi %21, %16 : i1
            %23 = scf.if %22 -> (f32) {
              %24 = memref.load %alloca[%arg7, %arg8] : memref<32x16xf32>
              scf.yield %24 : f32
            } else {
              scf.yield %cst_2 : f32
            }
            memref.store %23, %arg5[%10, %arg8] : memref<?x16xf32>
          }
        }
      }
    }
    return
  }
}

