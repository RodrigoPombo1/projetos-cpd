#define EXCLUDE_ORIGINAL_MAIN_FUNCTION // so we don't have the papi calls
#define TEST_MODE

#include "matrixproduct.cpp"

using namespace std;

// function to compare two matrices
bool compareMatrices(double* mat1, double* mat2, int size) {
    for (int i = 0; i < size * size; i++) {
        if (mat1[i] != mat2[i]) {
            return false;
        }
    }
    return true;
}

// function to print matrices (useful for when the test fails)
void printMatrix(double* mat, int size) {
    for (int i = 0; i < size; i++) {
        for (int j = 0; j < size; j++) {
            cout << mat[i * size + j] << " ";
        }
        cout << endl;
    }
}

// main but without the papi calls and tests all functions
int main (int argc, char *argv[]) {
    int lin = 4;
    int col = lin;
    int block_size = 2;

    double *result_matrix = (double *)malloc((lin * col) * sizeof(double));
    double *temp_matrix = (double *)malloc((lin * col) * sizeof(double));

    // run the first function and store the result (the one that was already implement so we know it's the right result)
    OnMult(lin, col, result_matrix);

    // test the other functions by comparing the result with the first one
    
    bool is_correct = true;

    int i;
    int j;
    // shouldn't be necessary because it already does that in the beginning but just to make sure
    for (i = 0; i < lin; i++) {
        for (j = 0; j < lin; j++) {
            temp_matrix[i * lin + j] = (double) 0;
		}
	}
    
    OnMultLine(lin, col, temp_matrix);
    if (!compareMatrices(result_matrix, temp_matrix, lin)) {
        is_correct = false;
        cout << "Test failed for OnMultLine" << endl;
        printMatrix(temp_matrix, lin);
    }

    is_correct = true;

    // shouldn't be necessary because it already does that in the beginning but just to make sure
    for (i = 0; i < lin; i++) {
        for (j = 0; j < lin; j++) {
            temp_matrix[i * lin + j] = (double) 0;
		}
	}

    OnMultBlock(lin, col, block_size, temp_matrix);
    if (!compareMatrices(result_matrix, temp_matrix, lin)) {
        is_correct = false;
        cout << "Test failed for OnMultBlock" << endl;
        printMatrix(temp_matrix, lin);
    }

    is_correct = true;
    
    // shouldn't be necessary because it already does that in the beginning but just to make sure
    for (i = 0; i < lin; i++) {
        for (j = 0; j < lin; j++) {
            temp_matrix[i * lin + j] = (double) 0;
		}
	}

    OnMultLineMultiCoreListing1(lin, col, temp_matrix);
    if (!compareMatrices(result_matrix, temp_matrix, lin)) {
        is_correct = false;
        cout << "Test failed for OnMultLineMultiCoreListing1" << endl;
        printMatrix(temp_matrix, lin);
    }
    
    is_correct = true;
    
    // shouldn't be necessary because it already does that in the beginning but just to make sure
    for (i = 0; i < lin; i++) {
        for (j = 0; j < lin; j++) {
            temp_matrix[i * lin + j] = (double) 0;
		}
	}

    OnMultLineMultiCoreListing2(lin, col, temp_matrix);
    if (!compareMatrices(result_matrix, temp_matrix, lin)) {
        is_correct = false;
        cout << "Test failed for OnMultiLineMultiCoreListing2" << endl;
        printMatrix(temp_matrix, lin);
    }

    if (is_correct) {
        cout << "Tests that weren't printed as failing passed!" << endl;
    }

    free(result_matrix);
    free(temp_matrix);

    return 0;
}