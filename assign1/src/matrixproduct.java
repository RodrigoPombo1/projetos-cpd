public class matrixproduct {
    public static void OnMult(int m_ar, int m_br) {
        double[] phc;
        phc = new double[m_ar * m_ar];
        
        long Time1, Time2;
        
        String st;
        double temp;
        int i, j, k;
        
        double[] pha, phb;
        
        pha = new double[m_ar * m_ar];
        phb = new double[m_ar * m_ar];
        
        for(i=0; i<m_ar; i++)
            for(j=0; j<m_ar; j++)
                pha[i*m_ar + j] = (double)1.0;
        
        for(i=0; i<m_br; i++)
            for(j=0; j<m_br; j++)
                phb[i*m_br + j] = (double)(i+1);
        
        Time1 = System.currentTimeMillis();
        
        for(i=0; i<m_ar; i++) {
            for(j=0; j<m_br; j++) {
                temp = 0;
                for(k=0; k<m_ar; k++) {
                    temp += pha[i*m_ar+k] * phb[k*m_br+j];
                }
                phc[i*m_ar+j]=temp;
            }
        }
        
        Time2 = System.currentTimeMillis();
        st = String.format("Time: %3.3f seconds\n", (double)(Time2 - Time1) / 1000);
        System.out.print(st);
        
        // display 10 elements of the result matrix to verify correctness
        System.out.println("Result matrix: ");
        for(i=0; i<1; i++) {
            for(j=0; j<Math.min(10,m_br); j++)
                System.out.print((int)phc[j] + " ");
        }
        System.out.println();
    }
    
    public static void OnMultLine(int matrix_a_size, int matrix_b_size) {
        double[] matrix_c_pointer;
        matrix_c_pointer = new double[matrix_a_size * matrix_a_size];
        
        long Time1, Time2;
        
        String st;
        // double temp;
        int i, j;
        // int k;
        
        double[] matrix_a_pointer, matrix_b_pointer;
        
        matrix_a_pointer = new double[matrix_a_size * matrix_a_size];
        matrix_b_pointer = new double[matrix_a_size * matrix_a_size];
        
        for(i=0; i<matrix_a_size; i++)
            for(j=0; j<matrix_a_size; j++)
                matrix_a_pointer[i*matrix_a_size + j] = (double)1.0;
        
        for(i=0; i<matrix_b_size; i++)
            for(j=0; j<matrix_b_size; j++)
                matrix_b_pointer[i*matrix_b_size + j] = (double)(i+1);
        
        for (i = 0; i < matrix_a_size; i++) {
            for (j = 0; j < matrix_a_size; j++) {
                matrix_c_pointer[i*matrix_a_size + j] = (double) 0;
            }
        }
        
        int matrix_a_line;
        int matrix_a_column;
        int matrix_b_column;
        int current_matrix_a_line_start_index;
        
        Time1 = System.currentTimeMillis();
        // start of algorithm
        
        // for each line in matrix a
        for(matrix_a_line = 0; matrix_a_line < matrix_a_size; matrix_a_line++) {
            // for each column in matrix a (we effectively have selected a specific element of the a matrix by having a line and column index of the matrix a)
            for (matrix_a_column = 0; matrix_a_column < matrix_a_size; matrix_a_column++) {
                current_matrix_a_line_start_index = matrix_a_line * matrix_a_size; // so we don't have to calculate it multiple times
                // for each column in matrix b (we are going to use the same line as matrix a so we only need to iterate over each column of b, to get each element)
                for (matrix_b_column = 0; matrix_b_column < matrix_a_size; matrix_b_column++) {
                    // instead of relying on a temp variable to accumulate the values, we accumulate them directly in the result matrix (matrix c)
                    // matrix_c[i, j] += matrix_a[i, k] * matrix_b[k, j]             (for all possible values of k)
                    matrix_c_pointer[current_matrix_a_line_start_index + matrix_b_column] += 
                        matrix_a_pointer[current_matrix_a_line_start_index + matrix_a_column] * 
                        matrix_b_pointer[(matrix_a_column * matrix_a_size) + matrix_b_column];
                }
            }
        }
        
        // end of algorithm
        Time2 = System.currentTimeMillis();
        st = String.format("Time: %3.3f seconds\n", (double)(Time2 - Time1) / 1000);
        System.out.print(st);
        
        // display 10 elements of the result matrix to verify correctness
        System.out.println("Result matrix: ");
        for(i=0; i<1; i++) {
            for(j=0; j<Math.min(10,matrix_b_size); j++)
                System.out.print((int)matrix_c_pointer[j] + " ");
        }
        System.out.println();
    }
    
    public static void OnMultBlock(int matrix_a_size, int matrix_b_size, int bkSize) {
        double[] matrix_c_pointer;
        matrix_c_pointer = new double[matrix_a_size * matrix_a_size];
        
        long Time1, Time2;
        
        String st;
        int i, j, k, ii, jj, kk, i_end, j_end, k_end, ii_x_matrix_a_size, kk_x_matrix_a_size;
        double matrix_a_element;
        
        double[] matrix_a_pointer, matrix_b_pointer;
        
        matrix_a_pointer = new double[matrix_a_size * matrix_a_size];
        matrix_b_pointer = new double[matrix_a_size * matrix_a_size];
        
        for(i=0; i<matrix_a_size; i++)
            for(j=0; j<matrix_a_size; j++)
                matrix_a_pointer[i*matrix_a_size + j] = (double)1.0;
        
        for(i=0; i<matrix_b_size; i++)
            for(j=0; j<matrix_b_size; j++)
                matrix_b_pointer[i*matrix_b_size + j] = (double)(i+1);
        
        for (i = 0; i < matrix_a_size; i++) {
            for (j = 0; j < matrix_a_size; j++) {
                matrix_c_pointer[i*matrix_a_size + j] = (double) 0;
            }
        }
        
        Time1 = System.currentTimeMillis();
        // start of algorithm
        
        // Block algorithm - following the line-based computation pattern
        for (i = 0; i < matrix_a_size; i = i + bkSize) {
            i_end = i + bkSize;
            if (i_end > matrix_a_size) {
                i_end = matrix_a_size;
            }
            
            for (j = 0; j < matrix_a_size; j = j + bkSize) {
                j_end = j + bkSize;
                if (j_end > matrix_a_size) {
                    j_end = matrix_a_size;
                }
                
                for (k = 0; k < matrix_a_size; k = k + bkSize) {
                    k_end = k + bkSize;
                    if (k_end > matrix_a_size) {
                        k_end = matrix_a_size;
                    }
                    
                    // Process this block
                    // go trough the block in matrix A
                    for (ii = i; ii < i_end; ii++) {
                        // this way we can already know the line of matrix a that we will use after
                        ii_x_matrix_a_size = ii * matrix_a_size;
                        // go through the block in matrix C
                        for (kk = k; kk < k_end; kk++) {
                            // since we already have kk now we can already get the element from the A matrix and store it's value 
                            matrix_a_element = matrix_a_pointer[ii*matrix_a_size + kk];
                            // we can also already have the result of kk * matrix_a_size to know the line in b that will be accessed
                            kk_x_matrix_a_size = kk * matrix_a_size;
                            // go through the block in matrix B
                            for (jj = j; jj < j_end; jj++) {
                                // we iterate over the matrix C pointer instead of the matrix A pointer
                                matrix_c_pointer[ii_x_matrix_a_size + jj] += matrix_a_element * matrix_b_pointer[kk_x_matrix_a_size + jj];
                            }
                        }
                    }
                }
            }
        }
            
        // end of algorithm
        Time2 = System.currentTimeMillis();
        st = String.format("Time: %3.3f seconds\n", (double)(Time2 - Time1) / 1000);
        System.out.print(st);
        
        // display 10 elements of the result matrix to verify correctness
        System.out.println("Result matrix: ");
        for(i=0; i<1; i++) {
            for(j=0; j<Math.min(10,matrix_b_size); j++)
                System.out.print((int)matrix_c_pointer[j] + " ");
        }
        System.out.println();
    }
    
    public static void main(String[] args) {
        java.util.Scanner scanner = new java.util.Scanner(System.in);
        int op = 1;
        int lin, col, blockSize;
        
        do {
            System.out.println("\n1. Multiplication");
            System.out.println("2. Line Multiplication");
            System.out.println("3. Block Multiplication");
            System.out.println("Selection?: ");
            op = scanner.nextInt();
            
            if (op == 0)
                break;
                
            System.out.print("Dimensions: lins=cols ? ");
            lin = scanner.nextInt();
            col = lin;
            
            switch (op) {
                case 1:
                    OnMult(lin, col);
                    break;
                case 2:
                    OnMultLine(lin, col);
                    break;
                case 3:
                    System.out.print("Block Size? ");
                    blockSize = scanner.nextInt();
                    OnMultBlock(lin, col, blockSize);
                    break;
            }
        } while (op != 0);
        
        scanner.close();
    }
}