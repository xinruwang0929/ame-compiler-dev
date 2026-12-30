#map = affine_map<(d0) -> (d0)>
#map1 = affine_map<(d0) -> ()>
module {
  func.func @mhc_pre_big_fuse(%arg0: memref<16x?x24xf32>, %arg1: memref<16x?xf32>, %arg2: memref<3xf32>, %arg3: memref<24xf32>, %arg4: memref<?x4x4096xbf16>, %arg5: memref<?x4xf32>, %arg6: memref<?x16xf32>, %arg7: memref<?x4096xbf16>) attributes {llvm.emit_c_interface} {
    %c4096 = arith.constant 4096 : index
    %c512 = arith.constant 512 : index
    %c8 = arith.constant 8 : index
    %c9 = arith.constant 9 : index
    %c3 = arith.constant 3 : index
    %c2 = arith.constant 2 : index
    %c4 = arith.constant 4 : index
    %c16 = arith.constant 16 : index
    %c24 = arith.constant 24 : index
    %c512_i32 = arith.constant 512 : i32
    %c8_i32 = arith.constant 8 : i32
    %cst = arith.constant 1.000000e+00 : f32
    %c4_i32 = arith.constant 4 : i32
    %cst_0 = arith.constant 9.99999997E-7 : f32
    %cst_1 = arith.constant 1.638400e+04 : f32
    %cst_2 = arith.constant 0.000000e+00 : bf16
    %cst_3 = arith.constant 0.000000e+00 : f32
    %c0 = arith.constant 0 : index
    %c1 = arith.constant 1 : index
    %alloca = memref.alloca() : memref<512xf32>
    %alloca_4 = memref.alloca() : memref<4x512xf32>
    %alloca_5 = memref.alloca() : memref<4xf32>
    %alloca_6 = memref.alloca() : memref<4xf32>
    %alloca_7 = memref.alloca() : memref<4xf32>
    %alloca_8 = memref.alloca() : memref<4x4xf32>
    %alloca_9 = memref.alloca() : memref<24xf32>
    %alloca_10 = memref.alloca() : memref<1xf32>
    %alloca_11 = memref.alloca() : memref<4x512xbf16>
    %alloca_12 = memref.alloca() : memref<4xf32>
    %alloca_13 = memref.alloca() : memref<24xf32>
    %dim = memref.dim %arg0, %c1 : memref<16x?x24xf32>
    scf.for %arg8 = %c0 to %dim step %c1 {
      linalg.fill ins(%cst_3 : f32) outs(%alloca_13 : memref<24xf32>)
      linalg.fill ins(%cst_3 : f32) outs(%alloca_12 : memref<4xf32>)
      linalg.fill ins(%cst_2 : bf16) outs(%alloca_11 : memref<4x512xbf16>)
      linalg.fill ins(%cst_3 : f32) outs(%alloca_10 : memref<1xf32>)
      linalg.fill ins(%cst_3 : f32) outs(%alloca_9 : memref<24xf32>)
      scf.for %arg9 = %c0 to %c24 step %c1 {
        memref.store %cst_3, %alloca_9[%arg9] : memref<24xf32>
      }
      memref.store %cst_3, %alloca_10[%c0] : memref<1xf32>
      scf.for %arg9 = %c0 to %c16 step %c1 {
        %109 = memref.load %alloca_10[%c0] : memref<1xf32>
        %110 = memref.load %arg1[%arg9, %arg8] : memref<16x?xf32>
        %111 = arith.addf %109, %110 : f32
        memref.store %111, %alloca_10[%c0] : memref<1xf32>
      }
      %0 = memref.load %alloca_10[%c0] : memref<1xf32>
      %1 = arith.divf %0, %cst_1 : f32
      %2 = arith.addf %1, %cst_0 : f32
      %3 = math.rsqrt %2 : f32
      memref.store %3, %alloca_10[%c0] : memref<1xf32>
      scf.parallel (%arg9) = (%c0) to (%c24) step (%c1) {
        memref.store %cst_3, %alloca_9[%arg9] : memref<24xf32>
        scf.for %arg10 = %c0 to %c16 step %c1 {
          %112 = memref.load %alloca_9[%arg9] : memref<24xf32>
          %113 = memref.load %arg0[%arg10, %arg8, %arg9] : memref<16x?x24xf32>
          %114 = arith.addf %112, %113 : f32
          memref.store %114, %alloca_9[%arg9] : memref<24xf32>
        }
        %109 = memref.load %alloca_9[%arg9] : memref<24xf32>
        %110 = memref.load %alloca_10[%c0] : memref<1xf32>
        %111 = arith.mulf %109, %110 : f32
        memref.store %111, %alloca_9[%arg9] : memref<24xf32>
        scf.reduce 
      }
      memref.copy %alloca_9, %alloca_13 : memref<24xf32> to memref<24xf32>
      linalg.fill ins(%cst_3 : f32) outs(%alloca_8 : memref<4x4xf32>)
      linalg.fill ins(%cst_3 : f32) outs(%alloca_7 : memref<4xf32>)
      linalg.fill ins(%cst_3 : f32) outs(%alloca_6 : memref<4xf32>)
      linalg.fill ins(%cst_3 : f32) outs(%alloca_5 : memref<4xf32>)
      scf.parallel (%arg9) = (%c0) to (%c4) step (%c1) {
        %109 = arith.index_cast %arg9 : index to i32
        %110 = arith.addi %109, %c4_i32 : i32
        %111 = arith.index_cast %110 : i32 to index
        %112 = memref.load %alloca_13[%111] : memref<24xf32>
        %113 = memref.load %arg2[%c1] : memref<3xf32>
        %114 = arith.mulf %112, %113 : f32
        %115 = memref.load %arg3[%111] : memref<24xf32>
        %116 = arith.addf %114, %115 : f32
        %117 = arith.subf %cst_3, %116 : f32
        %118 = math.exp %117 : f32
        %119 = arith.addf %118, %cst : f32
        %120 = arith.divf %cst, %119 : f32
        memref.store %120, %arg5[%arg8, %arg9] : memref<?x4xf32>
        scf.reduce 
      }
      scf.parallel (%arg9, %arg10) = (%c0, %c0) to (%c4, %c4) step (%c1, %c1) {
        %109 = arith.index_cast %arg9 : index to i32
        %110 = arith.muli %109, %c4_i32 : i32
        %111 = arith.index_cast %arg10 : index to i32
        %112 = arith.addi %110, %111 : i32
        %113 = arith.addi %112, %c8_i32 : i32
        %114 = arith.index_cast %113 : i32 to index
        %115 = memref.load %alloca_13[%114] : memref<24xf32>
        %116 = memref.load %arg2[%c2] : memref<3xf32>
        %117 = arith.mulf %115, %116 : f32
        %118 = memref.load %arg3[%114] : memref<24xf32>
        %119 = arith.addf %117, %118 : f32
        memref.store %119, %alloca_8[%arg9, %arg10] : memref<4x4xf32>
        scf.reduce 
      }
      %4 = memref.load %alloca_8[%c0, %c0] : memref<4x4xf32>
      %5 = memref.load %alloca_8[%c0, %c1] : memref<4x4xf32>
      %6 = arith.cmpf ogt, %4, %5 : f32
      %7 = arith.select %6, %4, %5 : f32
      %8 = memref.load %alloca_8[%c0, %c2] : memref<4x4xf32>
      %9 = arith.cmpf ogt, %7, %8 : f32
      %10 = arith.select %9, %7, %8 : f32
      %11 = memref.load %alloca_8[%c0, %c3] : memref<4x4xf32>
      %12 = arith.cmpf ogt, %10, %11 : f32
      %13 = arith.select %12, %10, %11 : f32
      memref.store %13, %alloca_5[%c0] : memref<4xf32>
      %14 = memref.load %alloca_8[%c1, %c0] : memref<4x4xf32>
      %15 = memref.load %alloca_8[%c1, %c1] : memref<4x4xf32>
      %16 = arith.cmpf ogt, %14, %15 : f32
      %17 = arith.select %16, %14, %15 : f32
      %18 = memref.load %alloca_8[%c1, %c2] : memref<4x4xf32>
      %19 = arith.cmpf ogt, %17, %18 : f32
      %20 = arith.select %19, %17, %18 : f32
      %21 = memref.load %alloca_8[%c1, %c3] : memref<4x4xf32>
      %22 = arith.cmpf ogt, %20, %21 : f32
      %23 = arith.select %22, %20, %21 : f32
      memref.store %23, %alloca_5[%c1] : memref<4xf32>
      %24 = memref.load %alloca_8[%c2, %c0] : memref<4x4xf32>
      %25 = memref.load %alloca_8[%c2, %c1] : memref<4x4xf32>
      %26 = arith.cmpf ogt, %24, %25 : f32
      %27 = arith.select %26, %24, %25 : f32
      %28 = memref.load %alloca_8[%c2, %c2] : memref<4x4xf32>
      %29 = arith.cmpf ogt, %27, %28 : f32
      %30 = arith.select %29, %27, %28 : f32
      %31 = memref.load %alloca_8[%c2, %c3] : memref<4x4xf32>
      %32 = arith.cmpf ogt, %30, %31 : f32
      %33 = arith.select %32, %30, %31 : f32
      memref.store %33, %alloca_5[%c2] : memref<4xf32>
      %34 = memref.load %alloca_8[%c3, %c0] : memref<4x4xf32>
      %35 = memref.load %alloca_8[%c3, %c1] : memref<4x4xf32>
      %36 = arith.cmpf ogt, %34, %35 : f32
      %37 = arith.select %36, %34, %35 : f32
      %38 = memref.load %alloca_8[%c3, %c2] : memref<4x4xf32>
      %39 = arith.cmpf ogt, %37, %38 : f32
      %40 = arith.select %39, %37, %38 : f32
      %41 = memref.load %alloca_8[%c3, %c3] : memref<4x4xf32>
      %42 = arith.cmpf ogt, %40, %41 : f32
      %43 = arith.select %42, %40, %41 : f32
      memref.store %43, %alloca_5[%c3] : memref<4xf32>
      scf.parallel (%arg9, %arg10) = (%c0, %c0) to (%c4, %c4) step (%c1, %c1) {
        %109 = memref.load %alloca_8[%arg9, %arg10] : memref<4x4xf32>
        %110 = memref.load %alloca_5[%arg9] : memref<4xf32>
        %111 = arith.subf %109, %110 : f32
        %112 = math.exp %111 : f32
        memref.store %112, %alloca_8[%arg9, %arg10] : memref<4x4xf32>
        scf.reduce 
      }
      %44 = memref.load %alloca_8[%c0, %c0] : memref<4x4xf32>
      %45 = arith.addf %44, %cst_3 : f32
      %46 = memref.load %alloca_8[%c0, %c1] : memref<4x4xf32>
      %47 = arith.addf %45, %46 : f32
      %48 = memref.load %alloca_8[%c0, %c2] : memref<4x4xf32>
      %49 = arith.addf %47, %48 : f32
      %50 = memref.load %alloca_8[%c0, %c3] : memref<4x4xf32>
      %51 = arith.addf %49, %50 : f32
      memref.store %51, %alloca_7[%c0] : memref<4xf32>
      %52 = memref.load %alloca_8[%c1, %c0] : memref<4x4xf32>
      %53 = arith.addf %52, %cst_3 : f32
      %54 = memref.load %alloca_8[%c1, %c1] : memref<4x4xf32>
      %55 = arith.addf %53, %54 : f32
      %56 = memref.load %alloca_8[%c1, %c2] : memref<4x4xf32>
      %57 = arith.addf %55, %56 : f32
      %58 = memref.load %alloca_8[%c1, %c3] : memref<4x4xf32>
      %59 = arith.addf %57, %58 : f32
      memref.store %59, %alloca_7[%c1] : memref<4xf32>
      %60 = memref.load %alloca_8[%c2, %c0] : memref<4x4xf32>
      %61 = arith.addf %60, %cst_3 : f32
      %62 = memref.load %alloca_8[%c2, %c1] : memref<4x4xf32>
      %63 = arith.addf %61, %62 : f32
      %64 = memref.load %alloca_8[%c2, %c2] : memref<4x4xf32>
      %65 = arith.addf %63, %64 : f32
      %66 = memref.load %alloca_8[%c2, %c3] : memref<4x4xf32>
      %67 = arith.addf %65, %66 : f32
      memref.store %67, %alloca_7[%c2] : memref<4xf32>
      %68 = memref.load %alloca_8[%c3, %c0] : memref<4x4xf32>
      %69 = arith.addf %68, %cst_3 : f32
      %70 = memref.load %alloca_8[%c3, %c1] : memref<4x4xf32>
      %71 = arith.addf %69, %70 : f32
      %72 = memref.load %alloca_8[%c3, %c2] : memref<4x4xf32>
      %73 = arith.addf %71, %72 : f32
      %74 = memref.load %alloca_8[%c3, %c3] : memref<4x4xf32>
      %75 = arith.addf %73, %74 : f32
      memref.store %75, %alloca_7[%c3] : memref<4xf32>
      scf.parallel (%arg9, %arg10) = (%c0, %c0) to (%c4, %c4) step (%c1, %c1) {
        %109 = memref.load %alloca_8[%arg9, %arg10] : memref<4x4xf32>
        %110 = memref.load %alloca_7[%arg9] : memref<4xf32>
        %111 = arith.divf %109, %110 : f32
        %112 = arith.addf %111, %cst_0 : f32
        memref.store %112, %alloca_8[%arg9, %arg10] : memref<4x4xf32>
        scf.reduce 
      }
      %76 = memref.load %alloca_8[%c0, %c0] : memref<4x4xf32>
      %77 = arith.addf %76, %cst_3 : f32
      %78 = memref.load %alloca_8[%c1, %c0] : memref<4x4xf32>
      %79 = arith.addf %77, %78 : f32
      %80 = memref.load %alloca_8[%c2, %c0] : memref<4x4xf32>
      %81 = arith.addf %79, %80 : f32
      %82 = memref.load %alloca_8[%c3, %c0] : memref<4x4xf32>
      %83 = arith.addf %81, %82 : f32
      memref.store %83, %alloca_6[%c0] : memref<4xf32>
      %84 = memref.load %alloca_8[%c0, %c1] : memref<4x4xf32>
      %85 = arith.addf %84, %cst_3 : f32
      %86 = memref.load %alloca_8[%c1, %c1] : memref<4x4xf32>
      %87 = arith.addf %85, %86 : f32
      %88 = memref.load %alloca_8[%c2, %c1] : memref<4x4xf32>
      %89 = arith.addf %87, %88 : f32
      %90 = memref.load %alloca_8[%c3, %c1] : memref<4x4xf32>
      %91 = arith.addf %89, %90 : f32
      memref.store %91, %alloca_6[%c1] : memref<4xf32>
      %92 = memref.load %alloca_8[%c0, %c2] : memref<4x4xf32>
      %93 = arith.addf %92, %cst_3 : f32
      %94 = memref.load %alloca_8[%c1, %c2] : memref<4x4xf32>
      %95 = arith.addf %93, %94 : f32
      %96 = memref.load %alloca_8[%c2, %c2] : memref<4x4xf32>
      %97 = arith.addf %95, %96 : f32
      %98 = memref.load %alloca_8[%c3, %c2] : memref<4x4xf32>
      %99 = arith.addf %97, %98 : f32
      memref.store %99, %alloca_6[%c2] : memref<4xf32>
      %100 = memref.load %alloca_8[%c0, %c3] : memref<4x4xf32>
      %101 = arith.addf %100, %cst_3 : f32
      %102 = memref.load %alloca_8[%c1, %c3] : memref<4x4xf32>
      %103 = arith.addf %101, %102 : f32
      %104 = memref.load %alloca_8[%c2, %c3] : memref<4x4xf32>
      %105 = arith.addf %103, %104 : f32
      %106 = memref.load %alloca_8[%c3, %c3] : memref<4x4xf32>
      %107 = arith.addf %105, %106 : f32
      memref.store %107, %alloca_6[%c3] : memref<4xf32>
      scf.parallel (%arg9, %arg10) = (%c0, %c0) to (%c4, %c4) step (%c1, %c1) {
        %109 = memref.load %alloca_8[%arg9, %arg10] : memref<4x4xf32>
        %110 = memref.load %alloca_6[%arg10] : memref<4xf32>
        %111 = arith.addf %110, %cst_0 : f32
        %112 = arith.divf %109, %111 : f32
        memref.store %112, %alloca_8[%arg9, %arg10] : memref<4x4xf32>
        scf.reduce 
      }
      scf.for %arg9 = %c0 to %c9 step %c1 {
        %109 = memref.load %alloca_8[%c0, %c0] : memref<4x4xf32>
        %110 = arith.addf %109, %cst_3 : f32
        %111 = memref.load %alloca_8[%c0, %c1] : memref<4x4xf32>
        %112 = arith.addf %110, %111 : f32
        %113 = memref.load %alloca_8[%c0, %c2] : memref<4x4xf32>
        %114 = arith.addf %112, %113 : f32
        %115 = memref.load %alloca_8[%c0, %c3] : memref<4x4xf32>
        %116 = arith.addf %114, %115 : f32
        memref.store %116, %alloca_7[%c0] : memref<4xf32>
        %117 = memref.load %alloca_8[%c1, %c0] : memref<4x4xf32>
        %118 = arith.addf %117, %cst_3 : f32
        %119 = memref.load %alloca_8[%c1, %c1] : memref<4x4xf32>
        %120 = arith.addf %118, %119 : f32
        %121 = memref.load %alloca_8[%c1, %c2] : memref<4x4xf32>
        %122 = arith.addf %120, %121 : f32
        %123 = memref.load %alloca_8[%c1, %c3] : memref<4x4xf32>
        %124 = arith.addf %122, %123 : f32
        memref.store %124, %alloca_7[%c1] : memref<4xf32>
        %125 = memref.load %alloca_8[%c2, %c0] : memref<4x4xf32>
        %126 = arith.addf %125, %cst_3 : f32
        %127 = memref.load %alloca_8[%c2, %c1] : memref<4x4xf32>
        %128 = arith.addf %126, %127 : f32
        %129 = memref.load %alloca_8[%c2, %c2] : memref<4x4xf32>
        %130 = arith.addf %128, %129 : f32
        %131 = memref.load %alloca_8[%c2, %c3] : memref<4x4xf32>
        %132 = arith.addf %130, %131 : f32
        memref.store %132, %alloca_7[%c2] : memref<4xf32>
        %133 = memref.load %alloca_8[%c3, %c0] : memref<4x4xf32>
        %134 = arith.addf %133, %cst_3 : f32
        %135 = memref.load %alloca_8[%c3, %c1] : memref<4x4xf32>
        %136 = arith.addf %134, %135 : f32
        %137 = memref.load %alloca_8[%c3, %c2] : memref<4x4xf32>
        %138 = arith.addf %136, %137 : f32
        %139 = memref.load %alloca_8[%c3, %c3] : memref<4x4xf32>
        %140 = arith.addf %138, %139 : f32
        memref.store %140, %alloca_7[%c3] : memref<4xf32>
        scf.parallel (%arg10, %arg11) = (%c0, %c0) to (%c4, %c4) step (%c1, %c1) {
          %173 = memref.load %alloca_8[%arg10, %arg11] : memref<4x4xf32>
          %174 = memref.load %alloca_7[%arg10] : memref<4xf32>
          %175 = arith.addf %174, %cst_0 : f32
          %176 = arith.divf %173, %175 : f32
          memref.store %176, %alloca_8[%arg10, %arg11] : memref<4x4xf32>
          scf.reduce 
        }
        %141 = memref.load %alloca_8[%c0, %c0] : memref<4x4xf32>
        %142 = arith.addf %141, %cst_3 : f32
        %143 = memref.load %alloca_8[%c1, %c0] : memref<4x4xf32>
        %144 = arith.addf %142, %143 : f32
        %145 = memref.load %alloca_8[%c2, %c0] : memref<4x4xf32>
        %146 = arith.addf %144, %145 : f32
        %147 = memref.load %alloca_8[%c3, %c0] : memref<4x4xf32>
        %148 = arith.addf %146, %147 : f32
        memref.store %148, %alloca_6[%c0] : memref<4xf32>
        %149 = memref.load %alloca_8[%c0, %c1] : memref<4x4xf32>
        %150 = arith.addf %149, %cst_3 : f32
        %151 = memref.load %alloca_8[%c1, %c1] : memref<4x4xf32>
        %152 = arith.addf %150, %151 : f32
        %153 = memref.load %alloca_8[%c2, %c1] : memref<4x4xf32>
        %154 = arith.addf %152, %153 : f32
        %155 = memref.load %alloca_8[%c3, %c1] : memref<4x4xf32>
        %156 = arith.addf %154, %155 : f32
        memref.store %156, %alloca_6[%c1] : memref<4xf32>
        %157 = memref.load %alloca_8[%c0, %c2] : memref<4x4xf32>
        %158 = arith.addf %157, %cst_3 : f32
        %159 = memref.load %alloca_8[%c1, %c2] : memref<4x4xf32>
        %160 = arith.addf %158, %159 : f32
        %161 = memref.load %alloca_8[%c2, %c2] : memref<4x4xf32>
        %162 = arith.addf %160, %161 : f32
        %163 = memref.load %alloca_8[%c3, %c2] : memref<4x4xf32>
        %164 = arith.addf %162, %163 : f32
        memref.store %164, %alloca_6[%c2] : memref<4xf32>
        %165 = memref.load %alloca_8[%c0, %c3] : memref<4x4xf32>
        %166 = arith.addf %165, %cst_3 : f32
        %167 = memref.load %alloca_8[%c1, %c3] : memref<4x4xf32>
        %168 = arith.addf %166, %167 : f32
        %169 = memref.load %alloca_8[%c2, %c3] : memref<4x4xf32>
        %170 = arith.addf %168, %169 : f32
        %171 = memref.load %alloca_8[%c3, %c3] : memref<4x4xf32>
        %172 = arith.addf %170, %171 : f32
        memref.store %172, %alloca_6[%c3] : memref<4xf32>
        scf.parallel (%arg10, %arg11) = (%c0, %c0) to (%c4, %c4) step (%c1, %c1) {
          %173 = memref.load %alloca_8[%arg10, %arg11] : memref<4x4xf32>
          %174 = memref.load %alloca_6[%arg11] : memref<4xf32>
          %175 = arith.addf %174, %cst_0 : f32
          %176 = arith.divf %173, %175 : f32
          memref.store %176, %alloca_8[%arg10, %arg11] : memref<4x4xf32>
          scf.reduce 
        }
      }
      scf.parallel (%arg9, %arg10) = (%c0, %c0) to (%c4, %c4) step (%c1, %c1) {
        %109 = arith.index_cast %arg9 : index to i32
        %110 = arith.muli %109, %c4_i32 : i32
        %111 = arith.index_cast %arg10 : index to i32
        %112 = arith.addi %110, %111 : i32
        %113 = arith.index_cast %112 : i32 to index
        %114 = memref.load %alloca_8[%arg9, %arg10] : memref<4x4xf32>
        memref.store %114, %arg6[%arg8, %113] : memref<?x16xf32>
        scf.reduce 
      }
      %subview = memref.subview %alloca_13[0] [4] [1] : memref<24xf32> to memref<4xf32, strided<[1]>>
      %subview_14 = memref.subview %arg3[0] [4] [1] : memref<24xf32> to memref<4xf32, strided<[1]>>
      %108 = memref.load %arg2[%c0] : memref<3xf32>
      linalg.generic {indexing_maps = [#map, #map, #map1, #map], iterator_types = ["parallel"]} ins(%subview, %subview_14, %108 : memref<4xf32, strided<[1]>>, memref<4xf32, strided<[1]>>, f32) outs(%alloca_12 : memref<4xf32>) {
      ^bb0(%in: f32, %in_15: f32, %in_16: f32, %out: f32):
        %109 = arith.mulf %in, %in_16 : f32
        %110 = arith.addf %109, %in_15 : f32
        %111 = arith.subf %cst_3, %110 : f32
        %112 = math.exp %111 : f32
        %113 = arith.addf %112, %cst : f32
        %114 = arith.divf %cst, %113 : f32
        %115 = arith.addf %114, %cst_0 : f32
        linalg.yield %115 : f32
      }
      linalg.fill ins(%cst_3 : f32) outs(%alloca_4 : memref<4x512xf32>)
      linalg.fill ins(%cst_3 : f32) outs(%alloca : memref<512xf32>)
      scf.for %arg9 = %c0 to %c8 step %c1 {
        scf.for %arg10 = %c0 to %c4 step %c1 {
          scf.for %arg11 = %c0 to %c512 step %c1 {
            %109 = arith.index_cast %arg9 : index to i32
            %110 = arith.muli %109, %c512_i32 : i32
            %111 = arith.index_cast %110 : i32 to index
            %112 = arith.addi %arg11, %111 : index
            %113 = arith.cmpi sge, %arg10, %c0 : index
            %114 = arith.cmpi slt, %arg10, %c4 : index
            %115 = arith.andi %113, %114 : i1
            %116 = arith.cmpi sge, %arg11, %c0 : index
            %117 = arith.andi %115, %116 : i1
            %118 = arith.cmpi slt, %arg11, %c512 : index
            %119 = arith.andi %117, %118 : i1
            scf.if %119 {
              %120 = arith.cmpi sge, %arg8, %c0 : index
              %121 = arith.cmpi slt, %arg8, %dim : index
              %122 = arith.andi %120, %121 : i1
              %123 = arith.andi %122, %113 : i1
              %124 = arith.andi %123, %114 : i1
              %125 = arith.cmpi sge, %112, %c0 : index
              %126 = arith.andi %124, %125 : i1
              %127 = arith.cmpi slt, %112, %c4096 : index
              %128 = arith.andi %126, %127 : i1
              %129 = scf.if %128 -> (bf16) {
                %130 = memref.load %arg4[%arg8, %arg10, %112] : memref<?x4x4096xbf16>
                scf.yield %130 : bf16
              } else {
                scf.yield %cst_2 : bf16
              }
              memref.store %129, %alloca_11[%arg10, %arg11] : memref<4x512xbf16>
            }
          }
        }
        scf.for %arg10 = %c0 to %c4 step %c1 {
          scf.for %arg11 = %c0 to %c512 step %c1 {
            %109 = arith.cmpi sge, %arg10, %c0 : index
            %110 = arith.cmpi slt, %arg10, %c4 : index
            %111 = arith.andi %109, %110 : i1
            %112 = arith.cmpi sge, %arg11, %c0 : index
            %113 = arith.andi %111, %112 : i1
            %114 = arith.cmpi slt, %arg11, %c512 : index
            %115 = arith.andi %113, %114 : i1
            scf.if %115 {
              %116 = scf.if %115 -> (f32) {
                %117 = memref.load %alloca_11[%arg10, %arg11] : memref<4x512xbf16>
                %118 = arith.extf %117 : bf16 to f32
                scf.yield %118 : f32
              } else {
                scf.yield %cst_3 : f32
              }
              memref.store %116, %alloca_4[%arg10, %arg11] : memref<4x512xf32>
            }
          }
        }
        scf.for %arg10 = %c0 to %c512 step %c1 {
          memref.store %cst_3, %alloca[%arg10] : memref<512xf32>
        }
        scf.for %arg10 = %c0 to %c4 step %c1 {
          %109 = memref.load %alloca_12[%arg10] : memref<4xf32>
          scf.parallel (%arg11) = (%c0) to (%c512) step (%c1) {
            %110 = memref.load %alloca[%arg11] : memref<512xf32>
            %111 = memref.load %alloca_4[%arg10, %arg11] : memref<4x512xf32>
            %112 = arith.mulf %109, %111 : f32
            %113 = arith.addf %110, %112 : f32
            memref.store %113, %alloca[%arg11] : memref<512xf32>
            scf.reduce 
          }
        }
        scf.for %arg10 = %c0 to %c512 step %c1 {
          %109 = arith.index_cast %arg9 : index to i32
          %110 = arith.muli %109, %c512_i32 : i32
          %111 = arith.index_cast %110 : i32 to index
          %112 = arith.addi %arg10, %111 : index
          %113 = arith.cmpi sge, %arg8, %c0 : index
          %114 = arith.cmpi slt, %arg8, %dim : index
          %115 = arith.andi %113, %114 : i1
          %116 = arith.cmpi sge, %112, %c0 : index
          %117 = arith.andi %115, %116 : i1
          %118 = arith.cmpi slt, %112, %c4096 : index
          %119 = arith.andi %117, %118 : i1
          scf.if %119 {
            %120 = arith.cmpi sge, %arg10, %c0 : index
            %121 = arith.cmpi slt, %arg10, %c512 : index
            %122 = arith.andi %120, %121 : i1
            %123 = scf.if %122 -> (bf16) {
              %124 = memref.load %alloca[%arg10] : memref<512xf32>
              %125 = arith.truncf %124 : f32 to bf16
              scf.yield %125 : bf16
            } else {
              scf.yield %cst_2 : bf16
            }
            memref.store %123, %arg7[%arg8, %112] : memref<?x4096xbf16>
          }
        }
      }
    }
    return
  }
}

