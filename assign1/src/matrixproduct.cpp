#include <stdio.h>
#include <iostream>
// #include <iomanip>
#include <time.h>
#include <cstdlib>
#include <chrono>

#ifndef EXCLUDE_ORIGINAL_MAIN_FUNCTION
#include <papi.h>
#endif

using namespace std;

#define SYSTEMTIME clock_t

#ifndef TEST_MODE
void OnMult(int m_ar, int m_br) 
{
	double *phc;
	phc = (double *)malloc((m_ar * m_ar) * sizeof(double));
# else
void OnMult(int m_ar, int m_br, double* phc) {
#endif
	SYSTEMTIME Time1, Time2;
	
	char st[100];
	double temp;
	int i, j, k;

	double *pha, *phb;
	

		
    pha = (double *)malloc((m_ar * m_ar) * sizeof(double));
	phb = (double *)malloc((m_ar * m_ar) * sizeof(double));

	for(i=0; i<m_ar; i++)
		for(j=0; j<m_ar; j++)
			pha[i*m_ar + j] = (double)1.0;



	for(i=0; i<m_br; i++)
		for(j=0; j<m_br; j++)
			phb[i*m_br + j] = (double)(i+1);



    Time1 = clock();

	for(i=0; i<m_ar; i++) // * matrix_size // everything inside this loop will be executed matrix_size times
	{	for( j=0; j<m_br; j++) // * matrix_size (total: matrix_size ^ 2) // everything inside this loop will be executed matrix_size * matrix_size times
		{	temp = 0;
			for( k=0; k<m_ar; k++) // * matrix_size (total: matrix_size ^ 3)
			{	
				temp += pha[i*m_ar+k] * phb[k*m_br+j];
			}
			phc[i*m_ar+j]=temp;
		}
	}


    Time2 = clock();
	sprintf(st, "Time: %3.3f seconds\n", (double)(Time2 - Time1) / CLOCKS_PER_SEC);
	cout << st;

	// display 10 elements of the result matrix tto verify correctness
	cout << "Result matrix: " << endl;
	for(i=0; i<1; i++)
	{	for(j=0; j<min(10,m_br); j++)
			cout << phc[j] << " ";
	}
	cout << endl;

    free(pha);
    free(phb);

#ifndef TEST_MODE
    free(phc);
#endif
}

// add code here for line x line matriz multiplication
#ifndef TEST_MODE
void OnMultLine(int matrix_a_size, int matrix_b_size) {
	double *matrix_c_pointer;
	matrix_c_pointer = (double *)malloc((matrix_a_size * matrix_a_size) * sizeof(double));
#else
void OnMultLine(int matrix_a_size, int matrix_b_size, double* matrix_c_pointer) {
#endif

	SYSTEMTIME Time1, Time2;
	
	char st[100];
	int i, j;

	double *matrix_a_pointer, *matrix_b_pointer;
	
    matrix_a_pointer = (double *)malloc((matrix_a_size * matrix_a_size) * sizeof(double));
	matrix_b_pointer = (double *)malloc((matrix_a_size * matrix_a_size) * sizeof(double));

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

    Time1 = clock();
	// start of algorithm

	// for each line in matrix a
	for(matrix_a_line = 0; matrix_a_line < matrix_a_size; matrix_a_line++) { // * matrix_size
		// for each column in matrix a (we effectively have selected a specific element of the a matrix by having a line and column index of the matrix a)
		for (matrix_a_column = 0; matrix_a_column < matrix_a_size; matrix_a_column++) { // * matrix_size (total: matrix_size ^ 2)
			current_matrix_a_line_start_index = matrix_a_line * matrix_a_size; // so we don't have to calculate it multiple times
			// for each column in matrix b (we are going to use the same line as matrix a so we only need to iterate over each column of b, to get each element)
			for (matrix_b_column = 0; matrix_b_column < matrix_a_size; matrix_b_column++) { // * matrix_size (total: matrix_size ^ 3)
				// instead of relying on a temp variable to accumulate the values, we accumulate them directly in the result matrix (matrix c)
				// matrix_c[i, j] += matrix_a[i, k] * matrix_b[k, j]             (for all possible values of k)
				matrix_c_pointer[current_matrix_a_line_start_index + matrix_b_column] += matrix_a_pointer[current_matrix_a_line_start_index + matrix_a_column] * matrix_b_pointer[(matrix_a_column * matrix_a_size)+ matrix_b_column];
			}
		}
	}

	// end of algorithm
    Time2 = clock();
	sprintf(st, "Time: %3.3f seconds\n", (double)(Time2 - Time1) / CLOCKS_PER_SEC);
	cout << st;

	// display 10 elements of the result matrix tto verify correctness
	cout << "Result matrix: " << endl;
	for(i=0; i<1; i++)
	{	for(j=0; j<min(10,matrix_b_size); j++)
			cout << matrix_c_pointer[j] << " ";
	}
	cout << endl;

    free(matrix_a_pointer);
    free(matrix_b_pointer);

#ifndef TEST_MODE
    free(matrix_c_pointer);    
#endif
}

// add code here for block x block matriz multiplication
#ifndef TEST_MODE
void OnMultBlock(int matrix_a_size, int matrix_b_size, int bkSize) {
	double *matrix_c_pointer;
	matrix_c_pointer = (double *)malloc((matrix_a_size * matrix_a_size) * sizeof(double));
#else
void OnMultBlock(int matrix_a_size, int matrix_b_size, int bkSize, double* matrix_c_pointer) {
#endif
    SYSTEMTIME Time1, Time2;
    
    char st[100];
    int i, j, k, ii, jj, kk, i_end, j_end, k_end, ii_x_matrix_a_size, kk_x_matrix_a_size;

	double matrix_a_element;

    double *matrix_a_pointer, *matrix_b_pointer;
    
    matrix_a_pointer = (double *)malloc((matrix_a_size * matrix_a_size) * sizeof(double));
    matrix_b_pointer = (double *)malloc((matrix_a_size * matrix_a_size) * sizeof(double));

    // Initialize matrix A with 1.0
    for(i=0; i<matrix_a_size; i++) {
        for(j=0; j<matrix_a_size; j++) {
            matrix_a_pointer[i*matrix_a_size + j] = (double)1.0;
        }
    }

    // Initialize matrix B with i+1
    for(i=0; i<matrix_b_size; i++) {
        for(j=0; j<matrix_b_size; j++) {
            matrix_b_pointer[i*matrix_b_size + j] = (double)(i+1);
        }
    }

    // Initialize result matrix with zeros
    for (i = 0; i < matrix_a_size; i++) {
        for (j = 0; j < matrix_a_size; j++) {
            matrix_c_pointer[i*matrix_a_size + j] = (double) 0;
        }
    }

    Time1 = clock();
    // Block algorithm - following the line-based computation pattern
    for (i = 0; i < matrix_a_size; i = i + bkSize) { // * number of blocks in the matrix
        i_end = i + bkSize;
        if (i_end > matrix_a_size) {
            i_end = matrix_a_size;
        }
        
        for (j = 0; j < matrix_a_size; j = j + bkSize) { // * number of blocks in the matrix (total: number of blocks in the matrix ^ 2)
            j_end = j + bkSize;
            if (j_end > matrix_a_size) {
                j_end = matrix_a_size;
            }
            
            for (k = 0; k < matrix_a_size; k = k + bkSize) { // * number of blocks in the matrix (total: number of blocks in the matrix ^ 3)
                k_end = k + bkSize;
                if (k_end > matrix_a_size) {
                    k_end = matrix_a_size;
                }
                
                // Process this block
				// go trough the block in matrix A
                for (ii = i; ii < i_end; ii++) { // * block size (total: block size * number of blocks in the matrix ^ 3)
					// this way we can already know the line of matrix a that we will use after
					ii_x_matrix_a_size = ii * matrix_a_size;
					// go through the block in matrix C
                    for (kk = k; kk < k_end; kk++) { // * block size (total: block size ^ 2 * number of blocks in the matrix ^ 3)
                        // since we already have kk now we can already get the element from the A matrix and store it's value 
                        matrix_a_element = matrix_a_pointer[ii*matrix_a_size + kk];
						// we can also already have the result of kk * matrix_a_size to know the line in b that will be accessed
						kk_x_matrix_a_size = kk * matrix_a_size;
                        // go through the block in matrix B
                        for (jj = j; jj < j_end; jj++) { // * block size (total: block size ^ 3 * number of blocks in the matrix ^ 3) // since number of blocks in the matrix = matrix size / block size, block size ^ 3 * number of blocks in the matrix ^ 3 <==> matrix size ^ 3
							// we iterate over the matrix C pointer instead of the matrix A pointer
                            matrix_c_pointer[ii_x_matrix_a_size + jj] += matrix_a_element * matrix_b_pointer[kk_x_matrix_a_size + jj];
                        }
                    }
                }
            }
        }
    }
    
    Time2 = clock();
    sprintf(st, "Time: %3.3f seconds\n", (double)(Time2 - Time1) / CLOCKS_PER_SEC);
    cout << st;

    // Display 10 elements of the result matrix to verify correctness
    cout << "Result matrix: " << endl;
    for(i=0; i<1; i++) {
        for(j=0; j<min(10,matrix_b_size); j++) {
            cout << (int)matrix_c_pointer[j] << " ";
        }
    }
    cout << endl;

    free(matrix_a_pointer);
    free(matrix_b_pointer);

#ifndef TEST_MODE
    free(matrix_c_pointer);
#endif
}

#ifndef TEST_MODE
void OnMultLineMultiCoreListing1(int matrix_a_size, int matrix_b_size) {
	double *matrix_c_pointer;
	matrix_c_pointer = (double *)malloc((matrix_a_size * matrix_a_size) * sizeof(double));
#else
void OnMultLineMultiCoreListing1(int matrix_a_size, int matrix_b_size, double *matrix_c_pointer) {
#endif
	auto Time1 = std::chrono::high_resolution_clock::now();
	auto Time2 = std::chrono::high_resolution_clock::now();
		
	char st[100];
	int i, j;

	double *matrix_a_pointer, *matrix_b_pointer;
	
    matrix_a_pointer = (double *)malloc((matrix_a_size * matrix_a_size) * sizeof(double));
	matrix_b_pointer = (double *)malloc((matrix_a_size * matrix_a_size) * sizeof(double));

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

    Time1 = std::chrono::high_resolution_clock::now();
	// start of algorithm

	// #pragma omp parallel for: will distribute the iterations of the outermost loop among multiple threads
	#pragma omp parallel for
	for (matrix_a_line = 0; matrix_a_line < matrix_a_size ; matrix_a_line++) {
		for (matrix_a_column = 0; matrix_a_column < matrix_a_size ; matrix_a_column++) {
			current_matrix_a_line_start_index = matrix_a_line * matrix_a_size;
			for (matrix_b_column = 0; matrix_b_column < matrix_a_size ; matrix_b_column++) {
				matrix_c_pointer[current_matrix_a_line_start_index + matrix_b_column] += matrix_a_pointer[current_matrix_a_line_start_index + matrix_a_column] * matrix_b_pointer[(matrix_a_column * matrix_a_size)+ matrix_b_column];
			}
		}
	}


	// end of algorithm
    Time2 = std::chrono::high_resolution_clock::now();
    auto duration = std::chrono::duration_cast<std::chrono::milliseconds>(Time2 - Time1).count() / 1000.0;
	sprintf(st, "Time: %3.3f seconds\n", duration);
	cout << st;

	// display 10 elements of the result matrix tto verify correctness
	cout << "Result matrix: " << endl;
	for(i=0; i<1; i++)
	{	for(j=0; j<min(10,matrix_b_size); j++)
			cout << matrix_c_pointer[j] << " ";
	}
	cout << endl;

    free(matrix_a_pointer);
    free(matrix_b_pointer);

#ifndef TEST_MODE
    free(matrix_c_pointer);    
#endif
}

#ifndef TEST_MODE
void OnMultLineMultiCoreListing2(int matrix_a_size, int matrix_b_size) {
	double *matrix_c_pointer;
	matrix_c_pointer = (double *)malloc((matrix_a_size * matrix_a_size) * sizeof(double));
#else
void OnMultLineMultiCoreListing2(int matrix_a_size, int matrix_b_size, double *matrix_c_pointer) {
#endif
	auto Time1 = std::chrono::high_resolution_clock::now();
	auto Time2 = std::chrono::high_resolution_clock::now();
	
	char st[100];
	int i, j;

	double *matrix_a_pointer, *matrix_b_pointer;
	
    matrix_a_pointer = (double *)malloc((matrix_a_size * matrix_a_size) * sizeof(double));
	matrix_b_pointer = (double *)malloc((matrix_a_size * matrix_a_size) * sizeof(double));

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

    Time1 = std::chrono::high_resolution_clock::now();
	// start of algorithm
	
	// private means each thread will have its own copy of the variable
	// shared means all threads will share these pointers
	// #pragma omp parallel creates multiple threads that will execute the following block of code in parallel
	#pragma omp parallel private(matrix_a_line, matrix_a_column, matrix_b_column) shared(matrix_a_pointer, matrix_b_pointer, matrix_c_pointer)
	for (matrix_a_line = 0; matrix_a_line < matrix_a_size ; matrix_a_line++) {
		for (matrix_a_column = 0; matrix_a_column < matrix_a_size ; matrix_a_column++) {
			// this loop will be the one that will be parallelized
			// since we are already iterating over the matrix_b_column and the matrix_c_pointer (as well as the matrix_b_pointer) are different for each iteration of the for loop we don't need to worry about multiple threads trying to write to the same memory location
			// #pragma omp for will distribute the iterations of the innermost loop among the threads created by the parallel region
			#pragma omp for
			for (matrix_b_column = 0; matrix_b_column < matrix_a_size ; matrix_b_column++) {
				matrix_c_pointer[(matrix_a_line * matrix_a_size) + matrix_b_column] += matrix_a_pointer[(matrix_a_line * matrix_a_size) + matrix_a_column] * matrix_b_pointer[(matrix_a_column * matrix_a_size)+ matrix_b_column];
			}
		}
	}

	// end of algorithm
    Time2 = std::chrono::high_resolution_clock::now();
    auto duration = std::chrono::duration_cast<std::chrono::milliseconds>(Time2 - Time1).count() / 1000.0;
    sprintf(st, "Time: %3.3f seconds\n", duration);
	cout << st;

	// display 10 elements of the result matrix tto verify correctness
	cout << "Result matrix: " << endl;
	for(i=0; i<1; i++)
	{	for(j=0; j<min(10,matrix_b_size); j++)
			cout << matrix_c_pointer[j] << " ";
	}
	cout << endl;

    free(matrix_a_pointer);
    free(matrix_b_pointer);

#ifndef TEST_MODE
    free(matrix_c_pointer);
#endif
}

#ifndef EXCLUDE_ORIGINAL_MAIN_FUNCTION // so we are able to test in a non native Linux environment
void handle_error (int retval)
{
  printf("PAPI error %d: %s\n", retval, PAPI_strerror(retval));
  exit(1);
}

void init_papi() {
  int retval = PAPI_library_init(PAPI_VER_CURRENT);
  if (retval != PAPI_VER_CURRENT && retval < 0) {
    printf("PAPI library version mismatch!\n");
    exit(1);
  }
  if (retval < 0) handle_error(retval);

  std::cout << "PAPI Version Number: MAJOR: " << PAPI_VERSION_MAJOR(retval)
            << " MINOR: " << PAPI_VERSION_MINOR(retval)
            << " REVISION: " << PAPI_VERSION_REVISION(retval) << "\n";
}

int main (int argc, char *argv[])
{

	char c;
	int lin, col, blockSize;
	int op;
	
	int EventSet = PAPI_NULL;
  	long long values[2];
  	int ret;
	

	ret = PAPI_library_init( PAPI_VER_CURRENT );
	if ( ret != PAPI_VER_CURRENT )
		std::cout << "FAIL" << endl;


	ret = PAPI_create_eventset(&EventSet);
		if (ret != PAPI_OK) cout << "ERROR: create eventset" << endl;


	ret = PAPI_add_event(EventSet,PAPI_L1_DCM );
	if (ret != PAPI_OK) cout << "ERROR: PAPI_L1_DCM" << endl;


	ret = PAPI_add_event(EventSet,PAPI_L2_DCM);
	if (ret != PAPI_OK) cout << "ERROR: PAPI_L2_DCM" << endl;


	op=1;
	do {
		cout << endl << "1. Multiplication" << endl;
		cout << "2. Line Multiplication" << endl;
		cout << "3. Block Multiplication" << endl;
		cout << "4. Line Multiplication multi-core Listing 1" << endl;
		cout << "5. Line Multiplication multi-core Listing 2" << endl;
		cout << "Selection?: ";
		cin >>op;
		if (op == 0)
			break;
		printf("Dimensions: lins=cols ? ");
   		cin >> lin;
   		col = lin;


		// Start counting
		ret = PAPI_start(EventSet);
		if (ret != PAPI_OK) cout << "ERROR: Start PAPI" << endl;

		switch (op){
			case 1: 
				OnMult(lin, col);
				break;
			case 2:
				OnMultLine(lin, col);  
				break;
			case 3:
				cout << "Block Size? ";
				cin >> blockSize;
				OnMultBlock(lin, col, blockSize);  
				break;
			case 4:
				OnMultLineMultiCoreListing1(lin, col);
				break;
			case 5:
				OnMultLineMultiCoreListing2(lin, col);
				break;
		}

  		ret = PAPI_stop(EventSet, values);
  		if (ret != PAPI_OK) cout << "ERROR: Stop PAPI" << endl;
  		printf("L1 DCM: %lld \n",values[0]);
  		printf("L2 DCM: %lld \n",values[1]);

		ret = PAPI_reset( EventSet );
		if ( ret != PAPI_OK )
			std::cout << "FAIL reset" << endl; 



	}while (op != 0);

	ret = PAPI_remove_event( EventSet, PAPI_L1_DCM );
	if ( ret != PAPI_OK )
		std::cout << "FAIL remove event" << endl; 

	ret = PAPI_remove_event( EventSet, PAPI_L2_DCM );
	if ( ret != PAPI_OK )
		std::cout << "FAIL remove event" << endl; 

	ret = PAPI_destroy_eventset( &EventSet );
	if ( ret != PAPI_OK )
		std::cout << "FAIL destroy" << endl;

}
#endif

